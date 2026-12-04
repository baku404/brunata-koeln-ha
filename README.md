# BRUNATA-METRONA Cologne for Home Assistant

![BRUNATA-METRONA](custom_components/brunata_koeln/brand/logo@2x.png)

Independent community integration for the [Cologne tenant portal](https://online.brunata-koeln.de/legacy/login). Not affiliated with BRUNATA-METRONA or Home Assistant.

**Version 1.1.0 - release candidate, not yet published.** Upgrade from 1.0.1 was live-tested on Home Assistant Core 2026.12.0 / Python 3.14.10: five heating sensors remain available and existing statistics are preserved. This account did not provide previous-period readings, so previous-year backfill has offline regression coverage only in this maintainer test. See the [verification record and known gaps](docs/VERIFICATION.md).

## Sensors

Up to five entities are created per advertised medium:

| Entity | Meaning |
| --- | --- |
| Latest reported month | Latest actual completed-month consumption |
| Property average | Actual average per tenancy for the same month |
| Deviation from property average | Own consumption relative to that average, in percent |
| Average daily distribution | Monthly own value divided by calendar days |
| Property average daily distribution | Monthly property average divided by calendar days |

Heating uses kWh; water retains its source volume unit. Missing values do not become zero. Comparison entities require supported comparison data. Percentage deviation is unavailable when the average is zero. Derived values display three decimals while internal precision is retained.

The daily entities use a current-month portal forecast when available and expose `data_basis: forecast` or `actual`, the source month, monthly value and allocation method. They represent **average daily distribution** (Durchschnittliche Tagesverteilung), not measured daily consumption. The three main entities remain actual-only. Weather adjustment and other portal display transformations are not requested.

## History and Energy

One shared coordinator fetches data every 24 hours using direct asynchronous HTTPS. No browser runtime, MQTT broker or separate app/container is needed. Transient HA retry behavior and manual refresh/reload may trigger additional requests.

On setup, upgrades and daily refresh, current-year readings are reconciled into four separate external statistics:

| Statistic ID suffix | Content |
| --- | --- |
| Original medium ID | Actual own monthly consumption |
| `_daily_average` | Own average daily distribution |
| `_property_average` | Actual property-average monthly consumption |
| `_property_daily_average` | Property average daily distribution |

Monthly statistics book the value in the month's final hour. Daily statistics distribute the month equally across calendar days, including leap years and DST days. Past day shares are booked in the day's final hour; today's provisional share is booked at local midnight, never at a future timestamp. There is no measured hourly profile.

Forecast daily shares extend only through today. Daily reconciliation updates revised forecasts; actual values replace the same month's provisional points and subsequent sums. Actual monthly statistics never contain projections. Stable IDs/timestamps prevent repeated fetches from adding duplicate consumption. The previous billing period shown in the portal's monthly comparison is imported into the same own-consumption statistics (monthly and daily) before the current year, only when all January–December months are present, and its closing sum becomes the current year's baseline; portal corrections to it are reconciled on each refresh. Without it, a stored prior-year closing sum is used as before.

Use one own-consumption statistic in the Energy dashboard, not both monthly and daily series. Heating in kWh can be selected in its Gas section as a display choice for district heat, without converting to gas volume. Property-average statistics are comparisons and must not be added to own total consumption. The integration never modifies dashboard/Energy preferences automatically. Normal entity history and imported external statistics are separate; use statistic cards for the historical series.

## Installation

### Marketplace (Home Assistant 2026.11 and later, recommended)

[Open in Home Assistant: Marketplace / HACS](https://my.home-assistant.io/redirect/hacs_repository/?owner=baku404&repository=brunata-koeln-ha&category=integration)

1. Open **Settings → Marketplace → Add from link**.
2. Enter `baku404/brunata-koeln-ha` (the full GitHub URL also works), then select **Add**. Connect GitHub if prompted. If a type is requested, choose **Integration**.
3. Open **BRUNATA-METRONA Cologne**, install the latest release and **restart Home Assistant** when prompted.
4. Complete **Connect your portal account** below.

Marketplace is built into Home Assistant 2026.11 and later; a separate HACS installation is unnecessary. See the [official custom-repository instructions](https://www.home-assistant.io/integrations/marketplace/#custom-repositories).

### HACS (Home Assistant 2026.10 and earlier)

Prerequisite: [HACS is installed and configured](https://www.hacs.xyz/docs/use/).

1. Open **HACS → three-dot menu → Custom repositories**.
2. Enter `https://github.com/baku404/brunata-koeln-ha`, choose **Integration**, and select **Add**.
3. Open **BRUNATA-METRONA Cologne**, download the latest release and **restart Home Assistant**.
4. Complete **Connect your portal account** below.

The installation link above also works with HACS. Home Assistant migrates existing HACS installations to Marketplace when upgrading to 2026.11 or later.

### Connect your portal account

1. Go to **Settings → Devices & services → Add integration** and search for **BRUNATA-METRONA Cologne**.
2. Enter your Cologne portal username/email and password, then submit the form.

Enter credentials only in Home Assistant; they are stored in its config entry. Protect configuration and backups.

### Updates and existing manual installations

Install future updates through **Marketplace** (or **HACS** on older Home Assistant versions), then restart Home Assistant. Take a backup before upgrading. If you previously copied the integration manually, add the same repository to Marketplace/HACS and install it over the existing installation. Keep the existing Devices & services entry: entity/statistic IDs and credentials are preserved; there is no need to remove or recreate the integration.

Compare the source month/value with the portal after setup. Removing an entry does not delete its imported statistics.

### Manual installation (fallback only)

Use this method only if Marketplace/HACS is unavailable.

1. Download `brunata_koeln.zip` from the [latest release](https://github.com/baku404/brunata-koeln-ha/releases/latest).
2. Create `config/custom_components/brunata_koeln/` in your Home Assistant configuration directory.
3. Extract the ZIP contents directly into that folder. `manifest.json` must be at `config/custom_components/brunata_koeln/manifest.json`, without an extra nested directory.
4. Restart Home Assistant, then complete **Connect your portal account** above.

## Limitations

- Cologne tenant accounts only; Munich SAP and international Brunata Online are different services.
- Only the portal-selected tenancy/default billing period. No explicit multi-property/period selection.
- Heating is live-tested; cold/hot water have synthetic coverage only.
- Gaps stop contiguous history import instead of fabricating zero consumption. Disappearing source data do not automatically delete existing records.
- Only complete January–December previous-year own-consumption data are reconciled. Incomplete prior periods leave stored history and year-end baselines untouched; older periods and previous-year property comparisons are not imported.
- No measured daily/hourly usage, cost estimates, weather adjustment or historical per-point forecast provenance labels.
- CAPTCHA or required portal review must be completed interactively. No automatic challenge solving or terms acceptance.

## Development checks

Use Python 3.14 for target HA work; standalone tests also run on Python 3.12.

```sh
python -m pip install -r requirements-dev.txt
python -m unittest discover -s tests -t . -v
python scripts/validate.py --release-tag v1.1.0
python -m ruff check .
python -m ruff format --check .
python scripts/package.py
```

Fixtures are synthetic. Local real-HTTPS tests use a test CA and never portal credentials. Interface doubles verify entity/recorder orchestration but are not a full HA test harness. CI includes official hassfest and HACS validation; their successful GitHub execution is reported under the repository Actions tab.

## Troubleshooting and security

`python scripts/check_portal.py --preflight` checks public login markup without credentials. The interactive checker uses masked/hidden password input, never command-line secrets. Diagnostics expose bounded stages/status/counts, not raw responses, cookies, tokens or account details. Do not upload raw HAR files or private pages.

The legacy backend requires browser-style cookie transmission and tenant context initialization; a redirect or cookie count alone does not prove authentication. Rejected credentials/interactive challenges stop login retries; temporary outages follow HA's normal update retry behavior.

See [architecture](docs/ARCHITECTURE.md), [transport contract](docs/TRANSPORT_CONTRACT.md), [verification](docs/VERIFICATION.md), [release process](docs/RELEASING.md), [contributing](CONTRIBUTING.md) and [security](SECURITY.md). MIT license: [LICENSE](LICENSE).

### Branding license

The MIT license applies to project code. The original BRUNATA-METRONA portal brand assets are excluded; see [brand provenance and rights](custom_components/brunata_koeln/brand/README.md). Their inclusion identifies compatibility, not affiliation or endorsement.
