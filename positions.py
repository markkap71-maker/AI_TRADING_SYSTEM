import os
import traceback
from dotenv import load_dotenv
from alpaca.trading.client import TradingClient

load_dotenv()

client = TradingClient(
    os.getenv("ALPACA_API_KEY"),
    os.getenv("ALPACA_SECRET_KEY"),
    paper=True
)

try:
    positions = client.get_all_positions()
    print("Number of positions returned:", len(positions))
    print("Raw positions response:", repr(positions))

    if not positions:
        print("No open positions returned by Alpaca.")
    for p in positions:
        print("=" * 30)
        print("Symbol:", getattr(p, "symbol", None))
        print("Qty:", getattr(p, "qty", None))
        print("Market Value:", getattr(p, "market_value", None))
        print("Unrealized P/L:", getattr(p, "unrealized_pl", None))
except Exception:
    print("An exception occurred while fetching positions:")
    traceback.print_exc()
