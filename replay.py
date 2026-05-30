"""Replay historical market data for backtesting and review."""
import csv
import time
from datetime import datetime
from typing import Callable, Dict, List, Optional


class MarketReplay:
    def __init__(self, csv_path: str, on_tick: Optional[Callable[[Dict[str, str]], None]] = None):
        self.csv_path = csv_path
        self.on_tick = on_tick or (lambda event: None)

    def replay(self, speed: float = 1.0) -> None:
        with open(self.csv_path, newline='', encoding='utf-8') as file:
            reader = csv.DictReader(file)
            for row in reader:
                event = {
                    "timestamp": row.get("timestamp") or datetime.utcnow().isoformat(),
                    "symbol": row.get("symbol"),
                    "price": float(row.get("price", 0.0)),
                    "volume": float(row.get("volume", 0.0)),
                }
                self.on_tick(event)
                time.sleep(max(0.0, 1.0 / speed))


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Replay historical market data from CSV.")
    parser.add_argument("csv_path", help="Path to the historical market data CSV file.")
    parser.add_argument("--speed", type=float, default=1.0, help="Replay speed multiplier.")
    args = parser.parse_args()

    def print_event(event: Dict[str, str]) -> None:
        print(event)

    replay = MarketReplay(args.csv_path, on_tick=print_event)
    replay.replay(speed=args.speed)
