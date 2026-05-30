"""Failure intelligence layer for classifying recurring trade and system failures."""
from collections import Counter
from typing import Dict, Any, Iterable, List


class FailureIntelligence:
    FAILURE_CONDITIONS = {
        "entry_failure": lambda trade: trade.get("status") == "rejected" and trade.get("entry_reason") not in {None, ""},
        "risk_failure": lambda trade: (trade.get("risk_result") or "").lower() != "passed",
        "critic_failure": lambda trade: trade.get("order_result") == "critic_rejected",
        "execution_failure": lambda trade: (trade.get("status") or "").lower() in {"failed", "canceled", "cancelled"},
        "strategy_failure": lambda trade: trade.get("outcome") in {"loss", "drawdown", "filtered_loser"},
    }

    def classify_trade(self, trade: Dict[str, Any]) -> List[str]:
        categories = [name for name, check in self.FAILURE_CONDITIONS.items() if check(trade)]
        if not categories and trade.get("status") == "filled" and trade.get("outcome") == "missed_winner":
            categories.append("missed_winner")
        return categories or ["unknown_failure"]

    def build_failure_report(self, trades: Iterable[Dict[str, Any]]) -> Dict[str, Any]:
        counts = Counter()
        examples: Dict[str, List[Dict[str, Any]]] = {}
        for trade in trades:
            categories = self.classify_trade(trade)
            for category in categories:
                counts[category] += 1
                if len(examples.get(category, [])) < 5:
                    examples.setdefault(category, []).append({
                        "trade_id": trade.get("trade_id"),
                        "symbol": trade.get("symbol"),
                        "strategy": trade.get("strategy"),
                        "reason": trade.get("entry_reason") or trade.get("exit_reason"),
                        "status": trade.get("status"),
                        "outcome": trade.get("outcome"),
                    })
        return {"counts": dict(counts), "examples": examples}
