# Advanced Risk Report

**Date**: May 29, 2026

## Risk tracking enhancements
- Duplicate orders detection is available via `risk_tracker.py`.
- Max orders per run are tracked from trade archive history.
- Strategy restrictions should use registry metadata; currently the registry is prepared and status metadata can be enforced in future logic.

## Current outputs
- `risk_tracker.py` exposes `find_duplicate_orders()`.
- `risk_tracker.py` exposes `max_orders_per_run()`.

## Future step
- Integrate registry-based strategy restrictions into execution/risk logic.
