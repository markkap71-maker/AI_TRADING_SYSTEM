# Version Control Report

**Date**: May 29, 2026

## Strategy Versioning
- Strategy identifiers should include semantic versioning: `Name_vMAJOR.MINOR` or `Name_vMAJOR` depending on preference.
- Registry stores `version` separately; `strategy_version` is written to archived trades for traceability.

## Infrastructure
- `strategy_registry.json` holds canonical strategy entries and versions.
- `journal` now records `strategy_version` for every trade to tie outcomes to code versions.

## Recommendation
- Adopt `MAJOR.MINOR` for strategy changes that may affect decision logic.
- Do not mutate historical strategy code; create new version entries instead.
