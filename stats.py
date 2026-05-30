"""Statistical utilities for trade and market analysis."""
from typing import Dict, List


def compute_statistics(trades: List[Dict[str, float]]) -> Dict[str, float]:
    if not trades:
        return {"trades": 0, "total_pnl": 0.0, "win_rate": 0.0, "average_pnl": 0.0}
    pnl_values = [float(trade.get("pnl", 0.0)) for trade in trades]
    wins = [value for value in pnl_values if value > 0]
    return {
        "trades": len(trades),
        "total_pnl": sum(pnl_values),
        "win_rate": len(wins) / len(trades),
        "average_pnl": sum(pnl_values) / len(trades),
    }
