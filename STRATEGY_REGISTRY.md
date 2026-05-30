# Strategy Registry

This registry records all known strategies, their versions, descriptions, parameters, and status.

Registry storage: `strategy_registry.json`

Example entries:

- `OpeningMomentum` v1.0 — active
- `DailyBreakout` v1.0 — inactive

To add a strategy, append a JSON object to `strategy_registry.json` with fields:
- `name` (string)
- `version` (string)
- `description` (string)
- `parameters` (object)
- `status` ("active"|"inactive"|"deprecated")
