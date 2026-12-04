# BRUNATA-METRONA Cologne 1.1.0

Adds previous-year own-consumption history from the portal's comparison chart, contributed by @Frogy76 in [PR #1](https://github.com/baku404/brunata-koeln-ha/pull/1).

## Changes

- Import complete January–December previous-year consumption into the existing monthly and average-daily statistics. The current year continues from the corrected prior-year closing sum, including when Recorder writes are still queued.
- Skip incomplete prior years entirely. A gap must not overwrite previously stored history or replace a stored December total with a partial prefix as January's baseline.
- Keep current sensors, property-average statistics, entity/statistic IDs and daily polling unchanged. No extra portal requests are required.
- Add Marketplace installation instructions for Home Assistant 2026.11+, HACS instructions for earlier versions and a shared installation link. Manual ZIP installation remains a fallback.

## Installation and upgrade

On Home Assistant 2026.11+, open **Settings → Marketplace → Add from link**, enter `baku404/brunata-koeln-ha`, add the integration repository and install this release. On older versions, use HACS custom repositories with the full GitHub URL and type **Integration**.

[Open repository in Marketplace / HACS](https://my.home-assistant.io/redirect/hacs_repository/?owner=baku404&repository=brunata-koeln-ha&category=integration)

Existing users: take a backup, update the installed repository and restart Home Assistant. Keep the existing Devices & services entry; no removal or credential re-entry is needed. A complete previous year is reconciled on the first successful refresh.

## Validation and limits

Offline regression tests include a stateful simulated Recorder with queued writes for monthly/daily year boundaries, incomplete years, corrected totals and repeat imports. This is not a full HA runtime test. The contributor reports a live heating check on HA 2026.11. The maintainer tested a local upgrade from 1.0.1 on HA 2026.12.0 / Python 3.14.10: all five heating sensors and the four existing statistical series were retained. This account returned no previous-period readings, so the maintainer did not live-verify previous-year backfill. The Marketplace installation path has not been tested end-to-end. Water parsing retains synthetic-only coverage.

Only the selected tenancy/default billing period and its displayed previous period are read. Incomplete previous years, older periods and previous-year property comparisons are not imported. Daily values are average monthly allocations, not measured daily consumption. See the [verification record](https://github.com/baku404/brunata-koeln-ha/blob/main/docs/VERIFICATION.md) for existing limitations.
