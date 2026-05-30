"""Execution package compatibility layer."""

import importlib.util
import sys
from pathlib import Path

PACKAGE_ROOT = Path(__file__).resolve().parent.parent
EXECUTION_MODULE_PATH = PACKAGE_ROOT / "execution.py"

ExecutionEngine = None

if EXECUTION_MODULE_PATH.exists():
    spec = importlib.util.spec_from_file_location("_execution_module", str(EXECUTION_MODULE_PATH))
    execution_module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = execution_module
    if spec.loader:
        spec.loader.exec_module(execution_module)
    ExecutionEngine = getattr(execution_module, "ExecutionEngine", None)
