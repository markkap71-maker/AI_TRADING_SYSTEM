# Next Recommended Phase

## Phase 6 continuation

1. Add CI and environment reproducibility
   - `requirements.txt` or `pyproject.toml`.
   - GitHub Actions workflow for unit tests.

2. Integrate paper broker adapter
   - Replace `PaperBroker` placeholder with a concrete paper-trading adapter.
   - Support order simulation and event capture for paper trading.

3. Add replay engine integration
   - Connect `ReplayBroker` to historical data and replay validation.
   - Add dataset manifests and deterministic seed handling.

4. Harden execution safety
   - Add explicit run-mode configuration.
   - Require manual approval flag for any non-simulated order flows.
   - Add stronger risk rule tests.

5. Expand monitoring and audit
   - Add structured event logging.
   - Persist analytics event history for audit and drift detection.
