
# txn_analyzer

A small Python CLI that analyzes payment transaction CSV files and flags simple anomalies.
Built to demonstrate **software development principles, data parsing, testing, and CLI design**.

## Features
- Load transactions from CSV with defensive parsing
- Compute summary stats (counts, approved volume, unique terminals)
- Detect anomalies:
  - High amount threshold (configurable)
  - Rapid duplicate transactions (same card + amount in a short window)
  - Frequent declines per card in a rolling window
- JSON or human-readable output
- Unit tests with `pytest`

## Quick Start
```bash
python -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
# Run on sample data
python -m txn_analyzer.cli data/sample_transactions.csv
# JSON output
python -m txn_analyzer.cli data/sample_transactions.csv --json
# Run tests
pytest -q
```

## Project Structure
```
txn_analyzer/
  txn_analyzer/
    __init__.py
    core.py
    cli.py
  tests/
    test_core.py
  data/
    sample_transactions.csv
  README.md
  requirements.txt
```

## Talking Points (for interviews / resume)
- Implemented dataclass-based domain model and pure functions for testability
- Used sorting, sliding windows, and counters for efficient analysis
- Added input validation and helpful error messages
- Provided CLI with argparse and optional JSON output
- Wrote unit tests to verify core behavior (pytest)
