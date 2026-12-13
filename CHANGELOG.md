# Changelog

## Unreleased

- Dashboard history is selectable: 7, 14 (default) or 30 days via `Budget.snapshot`, `dashboard.render` and the `--days` CLI option.

## 0.1.0

Initial development release.

- Added atomic SQLite reservations, settlement, duplicate detection and UTC spending caps.
- Added exact USD conversion, configurable token pricing and four usage readers.
- Added CLI reports, configurable warning thresholds and an offline HTML dashboard.
- Added offline tests, a concurrency benchmark and maintainer tooling.
