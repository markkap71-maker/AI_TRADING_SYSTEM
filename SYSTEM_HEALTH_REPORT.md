# System Health Report

**Date**: May 29, 2026

## Dead code / weak modules
- `orchestrator.py`: broken imports and unused runtime behavior.
- `self_improve.py`: depends on missing analytics and scorer classes.
- `execution.py`: placeholder engine with no integration.
- `dashboard.py`: stub logging interface only.

## Duplicate logic
- Trade journaling is duplicated between CSV and SQLite persist layers.
- Basic scoring logic is in `scoring.py` only, but no strategy abstraction layer exists yet.

## Fragile areas
- `replay_engine.py` currently depends on `market_context.price` and may skip records without it.
- `comparison_engine.py` uses raw fill rate approximations; actual acceptance/fill logic is not distinct.
- `risk_tracker.py` does duplicate detection only after the fact, not pre-execution.

## Missing tests
- No unit tests exist for journal, replay, analytics, comparison, or risk tracking.
- No integration tests cover a full paper trade pipeline.

## Severity ranking
1. `orchestrator.py` and `self_improve.py` broken stubs
2. Missing tests and automation
3. Lack of strategy abstraction / registry enforcement
4. Replay data quality dependence on market context
5. Risk rules not enforced by registry metadata
