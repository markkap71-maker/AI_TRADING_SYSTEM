"""Replay engine to load archived trades and compare decision logic.

Usage:
    from replay_engine import ReplayEngine
    re = ReplayEngine()
    re.compare_with_scorer()

The engine reads trades from the DatabaseManager trades table, attempts to reconstruct the market
context for each trade, re-scores the candidate using the provided scorer (default: scoring.score_candidates),
and writes a simple JSON report with comparisons.
"""
import json
from typing import Callable, Dict, Any, List, Optional

from database import DatabaseManager
import scoring


class ReplayEngine:
    def __init__(self, db: Optional[DatabaseManager] = None):
        self.db = db or DatabaseManager()

    def load_trades(self, filters: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        return self.db.query("trades", filters=filters)

    def _extract_candidate(self, trade: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        # Expect market_context to be a JSON string with at least price and volume
        mc = trade.get("market_context") or "{}"
        try:
            ctx = json.loads(mc) if isinstance(mc, str) else dict(mc)
        except Exception:
            ctx = {}

        price = ctx.get("price") or trade.get("entry_price")
        volume = ctx.get("volume") or ctx.get("vol")
        if price is None:
            return None
        return {"symbol": trade.get("symbol"), "price": price, "volume": volume or 0}

    def compare_with_scorer(self, scorer: Callable[[List[Dict[str, Any]]], List[Dict[str, Any]]] = scoring.score_candidates, out_path: str = "replay_comparison.json") -> str:
        trades = self.load_trades()
        comparisons: List[Dict[str, Any]] = []
        for t in trades:
            candidate = self._extract_candidate(t)
            if candidate is None:
                continue
            new_score = scorer([candidate])[0].get("score")
            comparisons.append({
                "trade_id": t.get("id"),
                "symbol": t.get("symbol"),
                "old_score": t.get("score"),
                "new_score": new_score,
                "strategy": t.get("strategy"),
                "run_id": t.get("run_id"),
            })

        with open(out_path, "w", encoding="utf-8") as f:
            json.dump(comparisons, f, indent=2)

        return out_path


if __name__ == "__main__":
    engine = ReplayEngine()
    path = engine.compare_with_scorer()
    print(f"Replay comparison written to {path}")
