# Phase 6 Roadmap

## Objective

Phase 6 is focused on turning the current adapter-based research framework into a cohesive operational pipeline with scanner integration, orchestrator maturity, simulator workflow stability, research validation, and reporting.

## Priority areas

### Scanner integration

- Harden `scanner.py` and candidate discovery.
- Ensure candidate metadata is structured for scoring, critic review, and replay.
- Add deterministic scan test coverage.

### Orchestrator integration

- Stabilize `HermesOrchestrator` cycle flow.
- Confirm orchestrator always uses `ExecutionAdapter` for journaling and execution.
- Add configuration flags for safe execution modes and manual approval.

### Simulator workflow

- Verify simulator broker behavior with realistic fill metadata.
- Capture execution events cleanly in the adapter event pipeline.
- Add regression coverage for simulator order flow.

### Research loop

- Strengthen experiment lifecycle tracking.
- Connect critic decisions to research archive records.
- Add replay comparisons for strategy validation.

### Daily reporting

- Define a daily report output from analytics events and journal history.
- Capture evaluation summaries, risk outcomes, and candidate decisions.
- Store daily report artifacts for audit.

### Weekly reporting

- Build weekly trend summaries for score distributions, critic outcomes, and execution readiness.
- Highlight research progress, experiment status, and risk deviations.

### Strategy validation workflow


## Recommended sequence

1. Add CI and reproducible dependencies.
2. Finish paper broker integration and safe replay data ingestion.
3. Harden orchestrator mode handling and manual approval.
4. Implement daily and weekly reporting templates.
5. Build validation workflows for strategy and experiment acceptance.
## Phase 7 preview

- Move from manual experiment tracking to an autonomous research loop centered on `ResearchEngine`.
- Emphasize reproducible replay-driven validation before any optimization.
