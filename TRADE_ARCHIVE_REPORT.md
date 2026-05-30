# Trade Archive Report

**Date**: May 29, 2026

## Purpose
Transform every trade into a reusable historical sample for replay, analysis, and model improvement.

## Stored Fields (archival schema)
- `timestamp`
- `symbol`
- `strategy`
- `strategy_version`
- `run_id`
- `score`
- `risk_result`
- `order_result`
- `notes`
- `market_context` (JSON)
- `entry_price`, `exit_price`, `pnl`

## Notes
- All trades are persisted to both CSV (`trades_journal.csv`) and SQLite (`journal_database.db`).
- `run_id` groups related trades from a single run/execution.
- `market_context` should include `price` and `volume` when available to enable deterministic replay.
