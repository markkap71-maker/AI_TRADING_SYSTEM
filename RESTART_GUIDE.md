# Restart Guide

Purpose
- Enable a future developer/session to pick up development quickly.

Environment setup
1. Create a Python venv in the repo root and activate it:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -U pip
```

2. (Optional) Install project dependencies if you maintain `requirements.txt`:

```powershell
pip install -r requirements.txt
```

Run tests

```powershell
python -m unittest discover -s tests
```

Key files & entry points
- `orchestrator.py` / `hermes.py`: orchestrator logic — start here for coordination work.
- `critic_adapter.py`: critic checks and archiving.
- `research_storage.py`: experiment / review archive.
- `experiment_lab.py`: experiment lifecycle API.
- `journal.py`: trade logging (CSV + SQLite).
- `analytics.py`: reporting helpers.

Working notes
- Tests currently pass locally (16 tests). Ensure DB handles are closed in any long-running scripts.
- No CI configured; commit changes and run tests locally.

Suggested first tasks for next session
1. Add `requirements.txt` and CI workflow.
2. Stabilize DB lifecycle and add connection pooling or context managers.
3. Harden orchestrator execution flags and simulator adapter.
