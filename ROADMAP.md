# Roadmap

Completed phases (summary)
- Inventory, critic expansion, research storage, Hermes skeleton, experiment lab, lifecycle diagnostics, test harness.

Phase 6 (recommended — starting point)
1. CI and reproducible environment
   - Add `requirements.txt` or `pyproject.toml` with pinned deps.
   - Add a GitHub Actions workflow to run tests and flake8/black on pushes.
2. Experiment reproducibility
   - Version datasets, add a `data/` manifest, and deterministic seeding.
   - Add experiment result signing and artifact registry.
3. Integration & staging
   - Implement a staging broker adapter (simulator) and integration tests.
   - Harden `orchestrator.py` to safely execute live trades only behind a flag.
   - Deploy `execution_adapter.py` and `broker_simulator.py` to support simulator/paper/replay modes.
   - Deploy `execution_adapter.py` and `broker_simulator.py` to support simulator/paper/replay modes.
4. Monitoring & observability
   - Add basic metrics (latency, stage success/failure rates) and logs aggregation.
5. Documentation & audit
   - Expand `HANDOFF.md`, create an `AUDIT.md` with evidence trails for experiments.

Success criteria for Phase 6
- Tests run on CI and pass on each PR.
- Experiments are reproducible end-to-end using manifest + seeds.
- Orchestrator has a safe 'execute' flag and simulator adapter.
