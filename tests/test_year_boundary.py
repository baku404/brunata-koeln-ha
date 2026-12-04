"""Regression tests with queued Recorder writes and persistent synthetic rows."""

import importlib.util
import sys
import unittest
from datetime import UTC, date, datetime
from pathlib import Path
from types import ModuleType, SimpleNamespace
from unittest.mock import Mock, patch
from zoneinfo import ZoneInfo

from brunata_client.models import MediumReadings, MonthlyReading

BERLIN = ZoneInfo("Europe/Berlin")
IDS = (
    "brunata_koeln:synthetic_heating",
    "brunata_koeln:synthetic_heating_daily_average",
)


class RecorderDouble:
    """Reads see committed rows only; imported rows wait until flush()."""

    def __init__(self):
        self.rows = {}
        self.pending = []

    async def execute(self, query):
        _, start, end, ids, *_ = query.args
        return {
            key: [
                dict(row)
                for moment, row in sorted(self.rows.get(key, {}).items())
                if start <= moment < end
            ]
            for key in ids
        }

    def add(self, hass, metadata, rows):
        self.pending.append((metadata["statistic_id"], [dict(row) for row in rows]))

    def flush(self):
        for key, rows in self.pending:
            target = self.rows.setdefault(key, {})
            for row in rows:
                target[row["start"]] = dict(row)
        self.pending.clear()


class YearBoundaryTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.recorder = RecorderDouble()
        modules = {
            name: ModuleType(name)
            for name in (
                "homeassistant",
                "homeassistant.components",
                "homeassistant.components.recorder",
                "homeassistant.components.recorder.models",
                "homeassistant.components.recorder.statistics",
            )
        }
        modules["homeassistant.components.recorder"].get_instance = lambda hass: (
            SimpleNamespace(
                async_add_executor_job=lambda query: self.recorder.execute(query)
            )
        )
        modules[
            "homeassistant.components.recorder.models"
        ].StatisticMeanType = SimpleNamespace(NONE=0)
        modules[
            "homeassistant.components.recorder.statistics"
        ].async_add_external_statistics = lambda *args: self.recorder.add(*args)
        modules[
            "homeassistant.components.recorder.statistics"
        ].statistics_during_period = Mock()
        path = (
            Path(__file__).resolve().parents[1]
            / "custom_components/brunata_koeln/statistics.py"
        )
        spec = importlib.util.spec_from_file_location("brunata_client.statistics", path)
        self.module = importlib.util.module_from_spec(spec)
        with patch.dict(sys.modules, modules):
            spec.loader.exec_module(self.module)
        self.clock = Mock(side_effect=datetime)
        self.clock.now.return_value = datetime(2026, 12, 4, tzinfo=BERLIN)

    async def refresh(self, previous, property_average=()):
        data = {
            "Heizung": MediumReadings(
                "Heizung",
                (MonthlyReading(date(2026, 1, 1), 10, "kWh"),),
                property_average=property_average,
                previous=previous,
            )
        }
        with patch.object(self.module, "datetime", self.clock):
            await self.module.import_history(
                "hass", SimpleNamespace(unique_id="synthetic"), data
            )

    def prior(self, missing=(), value=1):
        return tuple(
            MonthlyReading(date(2025, month, 1), value, "kWh")
            for month in range(1, 13)
            if month not in missing
        )

    def seed_closing(self, year, value):
        moment = datetime(year, 12, 31, 22, tzinfo=UTC)
        for key in IDS:
            self.recorder.rows[key] = {
                moment: {"start": moment, "sum": value, "state": value}
            }

    async def test_gap_cannot_replace_stored_december_or_january_baseline(self):
        for missing in ((3,), (1,), (12,), tuple(range(1, 13))):
            for key in IDS:
                with self.subTest(missing=missing, statistic_id=key):
                    self.recorder = RecorderDouble()
                    self.seed_closing(2025, 12)
                    await self.refresh(self.prior(missing))
                    queued = list(self.recorder.pending)
                    self.recorder.flush()
                    current = sorted(
                        (
                            row
                            for row in self.recorder.rows[key].values()
                            if row["start"].astimezone(BERLIN).year == 2026
                        ),
                        key=lambda row: row["start"],
                    )
                    # The original PR produces 2 here when March is missing,
                    # while the stored December row still contains 12.
                    self.assertEqual(current[0]["sum"], 12)
                    self.assertEqual(current[-1]["sum"], 22)
                    self.assertEqual(
                        self.recorder.rows[key][datetime(2025, 12, 31, 22, tzinfo=UTC)][
                            "sum"
                        ],
                        12,
                    )
                    self.assertTrue(
                        all(
                            row["start"].astimezone(BERLIN).year == 2026
                            for _, rows in queued
                            for row in rows
                        )
                    )

    async def test_complete_revisions_chain_before_async_recorder_flush(self):
        self.seed_closing(2024, 100)
        for value in (1, 2, 0):
            await self.refresh(tuple(reversed(self.prior(value=value))))
            for key in IDS:
                pending = [
                    rows
                    for series_id, rows in self.recorder.pending
                    if series_id == key
                ]
                self.assertEqual(len(pending), 2)
                self.assertEqual(pending[0][-1]["sum"], 100 + 12 * value)
                self.assertEqual(pending[1][0]["sum"], 100 + 12 * value)
                self.assertEqual(pending[1][-1]["sum"], 110 + 12 * value)
            self.recorder.flush()
        before = {key: dict(rows) for key, rows in self.recorder.rows.items()}
        await self.refresh(self.prior(value=0))
        self.recorder.flush()
        self.assertEqual(self.recorder.rows, before)

    async def test_incomplete_first_install_does_not_invent_previous_history(self):
        await self.refresh(self.prior(missing=(3,)))
        self.recorder.flush()
        for key in IDS:
            rows = sorted(
                self.recorder.rows[key].values(), key=lambda row: row["start"]
            )
            self.assertTrue(
                all(row["start"].astimezone(BERLIN).year == 2026 for row in rows)
            )
            self.assertEqual(rows[0]["sum"], 0)
            self.assertEqual(rows[-1]["sum"], 10)

    async def test_property_statistics_do_not_inherit_own_previous_total(self):
        await self.refresh(self.prior(), (MonthlyReading(date(2026, 1, 1), 5, "kWh"),))
        property_rows = [
            rows for key, rows in self.recorder.pending if "_property_" in key
        ]
        self.assertEqual(len(property_rows), 2)
        for rows in property_rows:
            self.assertEqual(rows[0]["sum"], 0)
            self.assertEqual(rows[-1]["sum"], 5)
