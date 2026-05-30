# Next Action Required

**Task**: Implement strategy abstraction and registry enforcement in the paper-trading pipeline.

Why:
- The current system has research infrastructure, but active strategies are not managed by the registry.
- Enforcing strategy metadata in live runs is essential for reliable comparisons.

Exact next engineering task:
1. Create a `Strategy` interface or abstract base class.
2. Load active strategies from `strategy_registry.json`.
3. Ensure `main.py` selects and logs a registered strategy by name and version.
4. Add tests that validate the registry is used and `strategy_version` is present in trade journals.
