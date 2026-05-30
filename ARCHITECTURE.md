# System Architecture

## System components

- `HermesOrchestrator` (`orchestrator.py`)
  - The central workflow coordinator.
  - Orchestrates scanning, scoring, critic review, risk gating, evaluation recording, optional execution, and event emission.
  - Delegates all execution and journal persistence to `ExecutionAdapter`.

- `ExecutionAdapter` (`execution_adapter.py`)
  - Unified adapter for mode-aware execution and evaluation logging.
  - Supports `simulator`, `paper`, and `replay` modes.
  - Emits journal, execution, and analytics events through callback handlers.
  - Owns broker instantiation and broker-level safety checks.

- Broker implementations (`broker_simulator.py`)
  - `SimulatorBroker`: returns simulated filled orders and realistic execution metadata.
  - `PaperBroker`: safe paper-trading placeholder for future integration.
  - `ReplayBroker`: safe replay placeholder for historical validation.

- `TradeJournal` (`journal.py`)
  - Persists records to CSV and SQLite for mirrored evaluation/execution history.
  - Receives data exclusively through the adapter layer.

- `CriticAdapter` (`critic_adapter.py`)
  - Encapsulates candidate review, hypothesis validation, replay review, and critic decision logic.
  - Produces structured critic outputs for orchestration and research journaling.

- `Scanner` and scoring modules
  - `scanner.py`: candidate discovery from market context.
  - Scoring logic evaluates symbols and emits scored trading candidates.

- Research and analytics modules
  - Produce analytics summaries, replay comparisons, experiment lifecycle records, and report-ready outputs.

## Module relationships

- `HermesOrchestrator` depends on:
  - `scanner`: market candidate generation.
  - `strategy` scoring: candidate ranking.
  - `CriticAdapter`: review and decisioning.
  - `RiskTracker`: safety gating.
  - `ExecutionAdapter`: evaluation recording and order execution.

- `ExecutionAdapter` depends on:
  - `broker_simulator.py`: mode-specific broker behavior.
  - `journal.py`: persistence of trade and evaluation records.
  - optional analytics callbacks for event emission.

- `CriticAdapter` is a downstream consumer of scored candidates and a source of decision metadata used by Hermes.

- `TradeJournal` is the persistence sink for both evaluation-only entries and executed order records.

## Execution flow

1. `HermesOrchestrator` starts a cycle.
2. `scanner.py` discovers raw market candidates.
3. Strategy scoring ranks candidates and assigns numerical scores.
4. `CriticAdapter` reviews scored candidates and returns decisions.
5. `RiskTracker` applies risk constraints to approved trades.
6. The orchestrator sends approved evaluations to `ExecutionAdapter.record_evaluation()`.
7. If execution is requested, `ExecutionAdapter.execute_order()` routes to the selected broker.
8. The adapter persists records in `TradeJournal` and emits journal/execution analytics events.

## Replay flow

1. Historical market or experiment data is loaded into the replay path.
2. `ReplayBroker` acts as a safe placeholder for replayed order handling.
3. Candidate reviews and critic decisions are recorded without live fills.
4. Replay analytics compare observed outcomes against strategy expectations.
5. Replayed events and journal entries are retained for later validation and research.

## Analytics flow

- Scoring outputs and critic decisions generate analytics signals.
- `ExecutionAdapter` emits analytics events during evaluation recording and order handling.
- Research/analytics modules consume events for summary reports, experiment archives, and trend analysis.
- Analytics flows are designed to be non-blocking and event-driven.

## Hermes flow

- Hermes is the orchestration layer that binds scanning, scoring, critic review, risk gating, and execution.
- It runs discrete cycles that produce evaluation records, execution events, and report-ready history.
- Hermes maintains a clean separation between decisioning and persistence by using `ExecutionAdapter`.

## Critic flow

- The `CriticAdapter` evaluates candidate trade proposals.
- It applies hypothesis checks, risk rationale, and experiment review logic.
- Its decision output informs whether a candidate is approved, rejected, or marked for further research.
- Critic metadata is attached to evaluation journal entries.

## Experiment flow

- Experiments are proposed, reviewed, and tracked through the research lifecycle.
- Evaluations and critic outcomes feed experiment records.
- Replays and variant reviews support experiment validation.
- Experiment outputs are archived for audit, future tuning, and research continuity.

## PHASE 7 - Autonomous Research Loop (preview)

- New `ResearchEngine` to orchestrate replay -> analytics -> critic -> hermes -> hypothesis -> experiment registry.
- Emphasis on evidence-before-optimization and no live trading during research.

