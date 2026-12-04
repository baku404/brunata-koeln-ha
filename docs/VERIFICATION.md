# Verification and release readiness

Reviewed: 2026-12-04. Local target: 1.1.0. Last deployed/verified build: unpublished 1.1.0 candidate, upgraded from 1.0.1 on Core 2026.12.0 / Python 3.14.10 (Home Assistant OS 18.4).

## Completed

- Authorized direct HTTPS login, protected-data verification, session/tenancy initialization and heating retrieval.
- UI setup and multiple development upgrades with existing entries, HA restart recovery and stable entity/statistic identities.
- Five live entities; native source unit/month, comparison and forecast provenance verified.
- Current-year actual monthly own/property statistics and daily distributions queried through Recorder. Actual month sums and daily-share totals agree; current forecasts stop at today.
- Display icons and precision verified in HA. No current projections in actual-only main sensors/statistics.
- Offline transport/parser/history/entity-interface/recorder-orchestration regression tests, including real local TLS, DST/leap years, duplicates, revised sums and forecast-to-actual replacement.

The 1.0.0 preparation additionally fixes forecast-only initial entity creation and uses a consistent refresh date for selection and allocation. This change is tested offline, not yet deployed.

## 1.1.0 verification scope

- Previous-period parsing and chaining originate in community PR #1 by @Frogy76. Its author reports a live heating check on HA 2026.11; this is contributor evidence, not a new maintainer live check.
- Maintainer regression tests use a stateful Recorder double with queued writes. A previous year missing March, January or December never overwrites stored December or lowers January's baseline. Full corrections, repeated imports, zero consumption, unsorted input and independent property baselines are covered.
- Incomplete previous years are skipped entirely; current-year imports continue with their stored baseline. No real account data are used in these tests.
- Local ZIP upgrade from 1.0.1 to the unpublished 1.1.0 candidate was tested on 2026-12-04 via the existing configuration entry. Restarts and authenticated portal retrieval succeeded; the 24-hour refresh interval and all five heating entities were retained.
- Before/after Recorder queries found the existing four current-year statistical series unchanged. The account returned no usable previous-period readings (`Previous period readings are missing`), so no previous-year rows were imported. This is not a live verification of previous-year backfill or a claim that the account has prior-year values.
- Diagnostics now expose fixed previous-period parser reasons, month counts and import eligibility without portal response bodies or credentials.
- Marketplace/HACS instructions are checked against the official Marketplace documentation. The candidate was installed locally, not through Marketplace; the Marketplace installation path remains untested end-to-end before publication.
- The maintainer chose to proceed without a new full HA/database backup. The old integration program files were archived locally; this code-only archive does not restore statistics.

## Known validation gaps

- User observation over multiple days and live actual-publication replacement; revision/replacement currently has offline coverage.
- Live session expiry, rejected credentials, reauthentication, outage recovery and deliberate unload/session-cleanup checks.
- Full automated tests against the real HA config-flow/coordinator/entity lifecycle. Current interface doubles are not full HA runtime tests.
- Public repository `baku404/brunata-koeln-ha` is confirmed. CI, hassfest and HACS passed on commit 808e84d; see GitHub Actions for checks on later commits.
- Establish supported HA version range beyond the single tested target.

## Known limitations

- Water schemas are synthetic-tested only; the authorized account advertises heating.
- Selected tenancy/default billing period plus the previous period shown on the same chart. No explicit property/period selection; periods older than the previous one are not imported.
- Missing months halt contiguous history imports. Source disappearance retains existing imported statistics pending review.
- Monthly data are not measured daily/hourly profiles. Forecast attribution is present on entity attributes; historical daily statistics contain reconciled allocations, not per-point provenance labels.
- No weather adjustment, costs, dashboard management or automatic Energy preference changes.

No credentials, account identifiers or private sample values are retained here. Release preparation does not authorize publication.

## Initial publication

The maintainer explicitly authorized initial public release on 2026-10-18 with the above limitations disclosed. CI and official hassfest/HACS validation passed after adding neutral heat brand assets and repository topics. Publication does not imply completion of the remaining live lifecycle/observation checks. No changes to the maintainer HA installation are made by publishing.
