"""Strategy comparison engine: computes basic metrics per strategy from the trades table.

Metrics produced per strategy:
- trade_count
- acceptance_rate (filled / signaled)
- fill_rate (filled / executed attempts)
- average_score
- placeholders for expectancy and win_rate

Usage:
    from comparison_engine import ComparisonEngine
    ce = ComparisonEngine()
    report = ce.generate_report()
"""
from typing import Dict, Any, List
from collections import defaultdict

from database import DatabaseManager


class ComparisonEngine:
    def __init__(self, db: DatabaseManager = None):
        self.db = db or DatabaseManager()

    def generate_report(self) -> Dict[str, Any]:
        rows = self.db.query("trades")
        per_strategy = defaultdict(list)
        for r in rows:
            per_strategy[r.get("strategy") or "<unknown>"].append(r)

        report = {}
        for strategy, trades in per_strategy.items():
            total = len(trades)
            filled = sum(1 for t in trades if (t.get("status") or "").lower() == "filled")
            attempts = total
            avg_score = sum((t.get("score") or 0) for t in trades) / total if total else 0.0
            acceptance_rate = filled / attempts if attempts else 0.0
            fill_rate = filled / attempts if attempts else 0.0
            report[strategy] = {
                "trade_count": total,
                "acceptance_rate": acceptance_rate,
                "fill_rate": fill_rate,
                "average_score": avg_score,
                "expectancy": None,
                "win_rate": None,
            }
        return report


if __name__ == "__main__":
    ce = ComparisonEngine()
    import json

    r = ce.generate_report()
    with open("strategy_comparison.json", "w", encoding="utf-8") as f:
        json.dump(r, f, indent=2)
    print("Wrote strategy_comparison.json")
