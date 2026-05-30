# TESTING REPORT
**Date**: May 29, 2026

## Manual validation performed
- `main.py`: executed successfully and logged a paper trade.
- `scanner.py`: executed and returned candidate symbols.
- `scoring.py`: validated via inspection; simple rule-based scoring.
- `risk.py`: inspected; fixed qty returned.
- `orders.py`: importable and used by `main.py`; order submission at least reaches Alpaca paper API.
- `journal.py`: verified CSV and SQLite persistence.
- `positions.py`: importable and retrieves Alpaca positions.
- `config.py`: validated structure and safety flags.
- `database.py`: compiled and integrated.

## Not yet tested independently
- `replay.py`: broken header prevents import.
- `orchestrator.py`: unusable stub.
- `dashboard.py`: logging only.

## Action items
- Add automated module-level tests for core modules.
- Add a test harness for `main.py` to avoid live execution during CI.
- Validate `orders.py` behavior with mocked Alpaca API.
