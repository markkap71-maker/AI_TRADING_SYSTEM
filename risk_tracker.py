"""Lightweight risk tracking analysis utilities.

Functions analyze historical trades to identify duplicate signals/orders and max orders per run.
"""
from collections import defaultdict
from typing import Dict, Any

from database import DatabaseManager


class RiskTracker:
    def __init__(self, db: DatabaseManager = None):
        self.db = db or DatabaseManager()

    def find_duplicate_orders(self):
        rows = self.db.query("trades")
        seen = defaultdict(list)
        for r in rows:
            key = (r.get("symbol"), r.get("run_id"))
            seen[key].append(r)
        duplicates = {k: v for k, v in seen.items() if len(v) > 1}
        return duplicates

    def max_orders_per_run(self):
        rows = self.db.query("trades")
        per_run = defaultdict(int)
        for r in rows:
            per_run[r.get("run_id")] += 1
        return dict(per_run)

    def can_execute(self, symbol: str, run_id: str, max_per_run: int = 1) -> bool:
        """Return True if executing a new order for `symbol` under `run_id` is allowed.

        Rules:
        - No duplicate symbol entries under same run_id.
        - Total orders for run_id must be < max_per_run.
        """
        rows = self.db.query("trades", filters={"run_id": run_id})
        # check duplicate symbol
        for r in rows:
            if (r.get("symbol") or "").upper() == (symbol or "").upper():
                return False
        # check max per run
        if len(rows) >= max_per_run:
            return False
        return True


if __name__ == "__main__":
    rt = RiskTracker()
    dups = rt.find_duplicate_orders()
    print(f"Found {len(dups)} duplicate symbol+run groups")
