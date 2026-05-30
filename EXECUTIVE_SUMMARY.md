# Executive Summary

## Purpose

This project is a research-first trading orchestration framework. It is designed to discover market candidates, score them, review them with a critic layer, apply risk gating, and persist evaluation and execution history without exposing the system to live trading risk.

## Current capabilities

- Scans symbols and generates candidate opportunities.
- Scores trade ideas through strategy logic.
- Reviews candidate proposals through a `CriticAdapter`.
- Records evaluation and execution journal entries through a unified `ExecutionAdapter`.
- Supports `simulator`, `paper`, and `replay` modes, with simulator mode currently functional.
- Persists trade history to CSV and SQLite via `TradeJournal`.
- Emits event-driven analytics and execution signals for future reporting.
- Routes all execution and persistence through a single adapter boundary.

## Completed phases

- Built the `HermesOrchestrator` as the central workflow coordinator.
- Implemented `ExecutionAdapter` and broker isolation in `broker_simulator.py`.
- Integrated evaluation journaling through the adapter instead of direct orchestrator writes.
- Added unit tests covering adapter behavior and orchestrator integration.
- Produced architecture and handoff documentation artifacts.

## Current limitations

- Live trading is intentionally not supported.
- `PaperBroker` and `ReplayBroker` are placeholders rather than full broker integrations.
- CI, dependency pinning, and reproducible environment setup are not yet implemented.
- End-to-end integration tests across strategy variants are incomplete.
- Analytics reporting and research workflows need additional infrastructure.

## Next priorities

- Stabilize the `paper` and `replay` paths with concrete broker and data integrations.
- Add CI and environment reproducibility.
- Expand end-to-end validation and audit coverage.
- Build structured reporting and experiment validation workflows.
