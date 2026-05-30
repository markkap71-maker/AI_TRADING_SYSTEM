import os
from datetime import datetime
from typing import Any, Dict, List

from dotenv import load_dotenv
from alpaca.data.historical import StockHistoricalDataClient
from alpaca.data.requests import StockSnapshotRequest

from config import ALPACA_API_KEY, ALPACA_SECRET_KEY, SYMBOLS

load_dotenv()

client = StockHistoricalDataClient(ALPACA_API_KEY, ALPACA_SECRET_KEY)


def scan_symbols(symbols: List[str] = SYMBOLS) -> List[Dict[str, Any]]:
    print("[scanner] Scanning symbols:", ", ".join(symbols))
    request = StockSnapshotRequest(symbol_or_symbols=symbols)

    try:
        snapshots = client.get_stock_snapshot(request)
    except Exception as exc:
        print("[scanner] Failed to fetch snapshots:", exc)
        return []

    candidates: List[Dict[str, Any]] = []

    for symbol, data in snapshots.items():
        price = None
        volume = 0

        if data.latest_trade:
            price = float(data.latest_trade.price)

        if data.minute_bar and price is None:
            price = float(data.minute_bar.close)

        if data.daily_bar:
            volume = int(data.daily_bar.volume or 0)
            if price is None:
                price = float(data.daily_bar.close)

        if price is None:
            print(f"[scanner] Skipping {symbol}: no price available")
            continue

        candidate = {
            "symbol": symbol,
            "price": price,
            "volume": volume,
            "timestamp": datetime.utcnow().isoformat(),
        }
        candidates.append(candidate)
        print(f"[scanner] candidate={candidate}")

    return candidates


if __name__ == "__main__":
    found = scan_symbols()
    print(f"[scanner] Found {len(found)} candidates")
    for item in found:
        print(item)
