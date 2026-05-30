# ARCHITECTURE REPORT
**Date**: May 29, 2026

## Current Architecture

The system currently implements a clear, paper-trading MVP flow:

- `main.py`: orchestrates the pipeline and selects registered strategies
- `scanner.py`: collects symbol snapshots from Alpaca
- `strategy.py`: defines strategy abstractions and built-in strategy implementations
- `strategy_registry.py`: loads registered strategy metadata
- `scoring.py`: legacy scoring logic; now used via strategy score methods
- `risk.py`: enforces paper-only mode and max position size = 1
- `orders.py`: executes Alpaca paper market buy orders
- `journal.py`: logs every trade to both CSV and SQLite with archival metadata
- `database.py`: persists trades, signals, and market data and upgrades missing columns
- `replay_engine.py`: loads historical trades and compares current scoring logic
- `comparison_engine.py`: computes strategy comparison metrics
- `analytics.py`: computes symbol, strategy, order, and journal statistics
- `risk_tracker.py`: analyzes duplicate orders and run-level limits
- `config.py`: centralizes watchlist, safety settings, journal/db paths, registry path, and Alpaca credentials

## Working Implementation

### Core Pipeline
- Scanner → Scoring → Risk → Execution → Journal is operational.
- `main.py` successfully executes the full paper-trading loop.
- `journal.py` persists to both `trades_journal.csv` and `journal_database.db`.
- `orders.py` submits paper-only orders with proper Alpaca request data.

### Key Boundaries
- Live trading is disabled by `config.PAPER = True`.
- Maximum position size is enforced through `risk.py`.
- `main.py` uses `strategy = 'rule_based_v1'` and logs score metadata.

## Incomplete or Unsupported Components

### Partially integrated / stubs
- `market_stream.py`: present, but not integrated into the core pipeline.
- `dashboard.py`: stub logging-only dashboard structure.
- `replay.py`: historical replay utility is now fixed, but further simulation support is still limited.

### Broken/Unused modules
- `orchestrator.py`: references missing classes and incompatible interfaces.
- `self_improve.py`: depends on missing analytics and scorer classes.
- `execution.py`: contains an unused ExecutionEngine class placeholder.
- `analytics/` package: empty placeholder only.
- `strategies/` package: scaffolding only.

## Dependency Notes
- `main.py` depends on `scanner.py`, `scoring.py`, `risk.py`, `orders.py`, `journal.py`.
- `journal.py` depends on `database.py` and `config.py`.
- `orders.py` depends on Alpaca SDK and environment credentials.
- `database.py` depends on `config.DB_PATH` and SQLite.

## Architecture Health Summary
- Core paper-trading pipeline: ✅ Stable
- Safety enforcement: ✅ Paper-only enforced
- Persistence: ✅ CSV + SQLite
- Analytics/reporting: ⚠️ Not implemented
- Orchestration/self-improvement: ⚠️ Not usable
