import os
from dotenv import load_dotenv

load_dotenv()

# ============================================================================
# ALPACA CREDENTIALS (from .env)
# ============================================================================
ALPACA_API_KEY = os.getenv("ALPACA_API_KEY")
ALPACA_SECRET_KEY = os.getenv("ALPACA_SECRET_KEY")

# ============================================================================
# TRADING MODE (PAPER ONLY - NEVER CHANGE)
# ============================================================================
PAPER = True  # ✅ ENFORCED: Paper trading only, no live orders

if not PAPER:
    raise RuntimeError("LIVE TRADING IS DISABLED. PAPER TRADING REQUIRED.")

# ============================================================================
# WATCHLIST
# ============================================================================
SYMBOLS = [
    "AAPL",
    "MSFT",
    "NVDA",
    "TSLA",
]

# ============================================================================
# JOURNAL & DATABASE PATHS
# ============================================================================
BASE_DIR = os.path.dirname(__file__)
JOURNAL_CSV_PATH = os.path.join(BASE_DIR, "trades_journal.csv")
DB_PATH = os.path.join(BASE_DIR, "journal_database.db")
LOGS_DIR = os.path.join(BASE_DIR, "logs")

# Ensure directories exist
os.makedirs(os.path.dirname(JOURNAL_CSV_PATH), exist_ok=True)
os.makedirs(os.path.dirname(DB_PATH) or BASE_DIR, exist_ok=True)
os.makedirs(LOGS_DIR, exist_ok=True)

# ============================================================================
# RISK MANAGEMENT (Safety Limits)
# ============================================================================
MAX_POSITION_SIZE = 1  # Maximum shares per order
MAX_POSITIONS = 100  # Maximum concurrent positions
MAX_POSITIONS_PER_SYMBOL = 1  # Maximum positions per symbol
ORDER_TIMEOUT_SECONDS = 300  # Give up on order after 5 minutes

# ============================================================================
# MARKET STREAM SETTINGS
# ============================================================================
STREAM_SETTINGS = {
    "polling_interval": 1.0,  # seconds between emulated market ticks
    "use_alpaca_stream": False,  # False = use fallback emulation
}

# ============================================================================
# LOGGING SETTINGS
# ============================================================================
LOG_LEVEL = "INFO"
LOG_FORMAT = "%(asctime)s [%(levelname)s] %(name)s: %(message)s"
LOG_FILE = os.path.join(LOGS_DIR, "trading.log")
STRATEGY_REGISTRY_PATH = os.path.join(BASE_DIR, "strategy_registry.json")
EXPERIMENTS_PATH = os.path.join(BASE_DIR, "experiments.json")
KNOWLEDGE_GRAPH_PATH = os.path.join(BASE_DIR, "knowledge_graph.json")
REPORT_ARCHIVE_PATH = os.path.join(BASE_DIR, "report_archive.json")
SYSTEM_INVENTORY_PATH = os.path.join(BASE_DIR, "system_inventory.json")
DEPENDENCY_GRAPH_PATH = os.path.join(BASE_DIR, "dependency_graph.json")
MODULE_REGISTRY_PATH = os.path.join(BASE_DIR, "module_registry.json")
RESEARCH_STORAGE_PATH = os.path.join(BASE_DIR, "research_repository.json")

# ============================================================================
# API VALIDATION
# ============================================================================
# Alpaca credentials are optional in paper-only mode. The trading system can run using
# simulated execution while preserving journal and validation infrastructure.
if not ALPACA_API_KEY or not ALPACA_SECRET_KEY:
    ALPACA_API_KEY = None
    ALPACA_SECRET_KEY = None
