<!-- contrib-pipeline:docs-development -->
# Development setup

## Prerequisites

- Python 3.10+
- git

## Setup

```bash
git clone https://github.com/NewFlipper/api-budget-guard.git
cd api-budget-guard
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt
pip install -e .
```

## Running tests

```bash
pytest
```

## Code style

Install the pre-commit hooks so whitespace, EOF, and YAML checks run
automatically on every commit:

```bash
pre-commit install
```

## Project layout

| Path | Purpose |
| ---- | ------- |
| `api_budget_guard/` | Package source |
| `tests/` | Test suite |
| `examples/` | Usage examples |
| `tools/` | Helper scripts |
| `docs/` | Documentation |
