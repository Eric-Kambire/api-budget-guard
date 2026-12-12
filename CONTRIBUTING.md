# Contributing

A useful bug report includes a small, fictional example and the exact behavior you expected. For a new provider, link the public usage schema and show how caching or reasoning affects the expected result. Please avoid pasting private payloads.

## Set up a checkout

Use Python 3.10 or later. The test suite runs without network access or API keys.

```sh
python -m unittest discover -s tests -v
python -m api_budget_guard demo
python -m examples.offline
python -m tools.benchmark --requests 1000 --workers 4
```

For packaging and quality checks, use a virtual environment:

```sh
python -m pip install -r requirements-dev.txt
python -m coverage run -m unittest discover -s tests
python -m coverage report
python -m ruff check .
python -m bandit -r api_budget_guard -ll
python -m build
python -m twine check --strict dist/*
```

The coverage target is 90%. Keep the library free of required third-party runtime dependencies. Test new accounting behavior at boundaries, during concurrent access and after exceptions.

## Good places to start

1. **Per-label CSV export.** Use the existing snapshot. Cover commas, quotes, Unicode and spreadsheet formula cells. Omit keys and ticket IDs.
2. **Per-model rate configuration.** Add a local JSON rate book that rejects ambiguous model aliases and missing prices. Test unknown models and cache pricing.
3. **Longer dashboard history.** Make the current 14-day chart selectable. Include an empty range, a leap day and a month boundary in tests.

Discuss substantial changes in an issue first. Submit focused pull requests with tests and clear reproduction steps. Do not commit live ledger files, credentials, or generated reports.
