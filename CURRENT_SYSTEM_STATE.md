# CURRENT SYSTEM STATE

**Date:** May 29, 2026

## Working modules
- `main.py`: Core pipeline executes successfully and submits Alpaca paper orders.
- `scanner.py`: Fetches symbol snapshots from Alpaca and returns candidate data.
- `scoring.py`: Scores candidates with a simple rule-based heuristic.
- `risk.py`: Provides fixed quantity sizing and enforces paper-only mode.
- `orders.py`: Executes Alpaca market buy orders in paper trading mode.
- `journal.py`: Logs trades to CSV and SQLite successfully.
- `positions.py`: Connects to Alpaca and reads open positions.
- `broker.py`: Connects to Alpaca account in paper mode.
- `database.py`: SQLite persistence layer for trades, signals, and market data.
- `config.py`: Contains safe paper-only enforcement and logging/journal settings.

## Broken modules
- `replay.py`: Contains a corrupted top line and is not currently a valid module.
- `orchestrator.py`: Imports missing classes (`AnalyticsEngine`, `Journal`, `RiskEngine`, `AIScorer`) and cannot run as-is.
- `self_improve.py`: Depends on missing analytics classes and is non-functional.

## Incomplete modules
- `dashboard.py`: Stub implementation only; not integrated.
- `market_stream.py`: Emulation stub, not integrated into the main pipeline.
- `analytics/`: Package exists but contains only an empty `__init__.py`.
- `strategies/`: Package exists but has no strategy implementations.
- `run_scanner.py`: Placeholder file.
- `run_positions.py`: Placeholder file.
- `setup_project.py`: Legacy scaffolding script, not part of current MVP.

## Unused modules or duplicate logic
- `execution.py`: Contains an execution engine class that is currently unused by `main.py`.
- `broker.py`: Useful utility, but not part of the current MVP flow.
- `cancel_orders.py`: Useful maintenance script, not part of the pipeline.
- `market_test.py`, `buy_test.py`, `test.py`: Utility/test scripts separate from the core flow.
- `risk_deprecated/` and `journal_deprecated/`: Renamed deprecated package directories after module shadowing was resolved.

## Notes
- The main execution path is stable for paper trading, but analytics/reporting is not yet implemented.
- The system contains two levels of journaling: CSV and SQLite, both currently functional.
- Shadowed package directories were renamed to avoid import conflicts.
