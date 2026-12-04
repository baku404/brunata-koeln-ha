"""Allowlisted diagnostics without account identifiers or response bodies."""

from datetime import datetime
from zoneinfo import ZoneInfo

from homeassistant.core import HomeAssistant

from . import BrunataConfigEntry
from .statistics import _complete_year


async def async_get_config_entry_diagnostics(
    hass: HomeAssistant, entry: BrunataConfigEntry
):
    """Report only safe operational status."""
    coordinator = entry.runtime_data.coordinator
    year = datetime.now(ZoneInfo("Europe/Berlin")).year
    return {
        "last_update_success": coordinator.last_update_success,
        "previous_period_reason": coordinator.client.safe_diagnostics.get(
            "previous_period_reason"
        ),
        "previous_period_unavailable": bool(
            coordinator.client.safe_diagnostics.get(
                "previous_period_unavailable", False
            )
        ),
        "update_interval_seconds": coordinator.update_interval.total_seconds(),
        "media": [
            {
                "medium": medium,
                "unit": data.latest.unit if data.latest else None,
                "reported_months": len(data.readings),
                "previous_reported_months": len(data.previous),
                "previous_year_import_eligible": _complete_year(
                    data.previous, year - 1
                ),
            }
            for medium, data in (coordinator.data or {}).items()
        ],
    }
