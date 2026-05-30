"""Journal package exports for paper trading."""
import csv
import json
import os
from datetime import datetime
from typing import Dict, Optional

from config import JOURNAL_CSV_PATH
from database import DatabaseManager

os.makedirs(os.path.dirname(JOURNAL_CSV_PATH), exist_ok=True)


class TradeJournal:
    FIELDNAMES = [
        "timestamp",
        "symbol",
        "side",
        "qty",
        "status",
        "order_id",
        "submitted_at",
        "filled_at",
        "notes",
        "strategy",
        "score",
    ]

    def __init__(self, path: str = JOURNAL_CSV_PATH):
        self.path = path
        self._ensure_file()
        self.db = DatabaseManager()

    def _ensure_file(self) -> None:
        if not os.path.exists(self.path):
            with open(self.path, "w", newline="", encoding="utf-8") as file:
                writer = csv.DictWriter(file, fieldnames=self.FIELDNAMES)
                writer.writeheader()

    def _format_timestamp(self, value: Optional[object]) -> Optional[str]:
        if value is None:
            return None
        if hasattr(value, "isoformat"):
            return value.isoformat()
        return str(value)

    def log_trade(
        self,
        symbol: str,
        side: str,
        qty: int,
        status: str,
        order_id: str,
        submitted_at: Optional[object] = None,
        filled_at: Optional[object] = None,
        notes: str = "",
        strategy: str = "",
        score: float = 0.0,
    ) -> None:
        row = {
            "timestamp": datetime.utcnow().isoformat(),
            "symbol": symbol,
            "side": side,
            "qty": qty,
            "status": status,
            "order_id": order_id,
            "submitted_at": self._format_timestamp(submitted_at),
            "filled_at": self._format_timestamp(filled_at),
            "notes": notes,
            "strategy": strategy,
            "score": score,
        }

        with open(self.path, "a", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=self.FIELDNAMES)
            writer.writerow(row)

        db_record = {
            "timestamp": row["timestamp"],
            "symbol": symbol,
            "side": side,
            "qty": qty,
            "status": status,
            "order_id": order_id,
            "submitted_at": row["submitted_at"],
            "filled_at": row["filled_at"],
            "notes": notes,
            "strategy": strategy,
            "score": score,
            "entry_price": None,
            "exit_price": None,
            "pnl": None,
            "metadata": json.dumps({}),
        }
        self.db.insert_trade(db_record)

        print(f"[journal] Logged trade: {row}")

    def close(self) -> None:
        self.db.close()
