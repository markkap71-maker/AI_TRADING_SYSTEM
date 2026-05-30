"""Analytics package compatibility layer."""

import importlib.util
import sys
from pathlib import Path

PACKAGE_ROOT = Path(__file__).resolve().parent.parent
ANALYTICS_MODULE_PATH = PACKAGE_ROOT / "analytics.py"

Analytics = None
AnalyticsEngine = None

if ANALYTICS_MODULE_PATH.exists():
    spec = importlib.util.spec_from_file_location("_analytics_module", str(ANALYTICS_MODULE_PATH))
    analytics_module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = analytics_module
    if spec.loader:
        spec.loader.exec_module(analytics_module)
    Analytics = getattr(analytics_module, "Analytics", None)
    AnalyticsEngine = Analytics
