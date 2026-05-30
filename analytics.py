"""Analytics utilities for symbol, strategy, order and journal statistics."""
import logging
from collections import defaultdict
from datetime import datetime
from typing import Dict, Any, List, Optional

from comparison_engine import ComparisonEngine
from database import DatabaseManager

logger = logging.getLogger(__name__)


class Analytics:
    def __init__(self, db: DatabaseManager = None):
        self.db = db or DatabaseManager()

    def trades(self) -> List[Dict[str, Any]]:
        return self.db.query("trades")

    def symbol_stats(self) -> Dict[str, Any]:
        rows = self.trades()
        per_symbol = defaultdict(list)
        for r in rows:
            per_symbol[r.get("symbol")].append(r)

        stats: Dict[str, Any] = {}
        for symbol, trades in per_symbol.items():
            stats[symbol] = {
                "trade_count": len(trades),
                "avg_score": self._safe_avg([t.get("score") for t in trades]),
                "win_rate": self._win_rate(trades),
                "avg_pnl": self._safe_avg([t.get("pnl") for t in trades]),
            }
        return stats

    def strategy_stats(self) -> Dict[str, Any]:
        return ComparisonEngine(self.db).generate_report()

    def order_stats(self) -> Dict[str, Any]:
        rows = self.trades()
        return {
            "total_trades": len(rows),
            "orders_recorded": sum(1 for r in rows if r.get("order_id")),
            "filled_trades": sum(1 for r in rows if (r.get("status") or "").lower() == "filled"),
        }

    def journal_stats(self) -> Dict[str, Any]:
        rows = self.trades()
        return {
            "total_journal_entries": len(rows),
            "unique_strategies": len({r.get("strategy") for r in rows}),
        }

    def performance_report(self) -> Dict[str, Any]:
        rows = self.trades()
        return {
            "win_rate": self._win_rate(rows),
            "profit_factor": self._profit_factor(rows),
            "average_r": self._average_r(rows),
            "expectancy": self._expectancy(rows),
            "drawdown": self._max_drawdown(rows),
            "sharpe": self._sharpe_ratio(rows),
            "avg_trade_duration": self._avg_duration(rows),
            "capital_efficiency": self.capital_efficiency(rows),
        }

    def strategy_performance(self) -> Dict[str, Any]:
        rows = self.trades()
        by_strategy = defaultdict(list)
        for r in rows:
            by_strategy[r.get("strategy") or "<unknown>"].append(r)

        report: Dict[str, Any] = {}
        for name, trades in by_strategy.items():
            report[name] = {
                "trade_count": len(trades),
                "win_rate": self._win_rate(trades),
                "profit_factor": self._profit_factor(trades),
                "average_r": self._average_r(trades),
                "expectancy": self._expectancy(trades),
                "avg_score": self._safe_avg([t.get("score") for t in trades]),
            }
        return report

    def ticker_performance(self) -> Dict[str, Any]:
        rows = self.trades()
        by_symbol = defaultdict(list)
        for r in rows:
            by_symbol[r.get("symbol") or "<unknown>"].append(r)

        report: Dict[str, Any] = {}
        for symbol, trades in by_symbol.items():
            report[symbol] = {
                "trade_count": len(trades),
                "win_rate": self._win_rate(trades),
                "avg_pnl": self._safe_avg([t.get("pnl") for t in trades]),
                "profit_factor": self._profit_factor(trades),
            }
        return report

    def time_of_day_performance(self) -> Dict[str, Any]:
        rows = self.trades()
        by_hour = defaultdict(list)
        for r in rows:
            timestamp = r.get("timestamp")
            hour = self._extract_hour(timestamp)
            by_hour[hour].append(r)

        return {
            f"{hour}:00": {
                "trade_count": len(trades),
                "win_rate": self._win_rate(trades),
                "avg_pnl": self._safe_avg([t.get("pnl") for t in trades]),
            }
            for hour, trades in sorted(by_hour.items())
        }

    def regime_performance(self) -> Dict[str, Any]:
        rows = self.trades()
        by_regime = defaultdict(list)
        for r in rows:
            regime = r.get("market_regime") or "unknown"
            by_regime[regime].append(r)

        return {
            regime: {
                "trade_count": len(trades),
                "win_rate": self._win_rate(trades),
                "avg_pnl": self._safe_avg([t.get("pnl") for t in trades]),
            }
            for regime, trades in by_regime.items()
        }

    def risk_distribution(self) -> Dict[str, Any]:
        rows = self.trades()
        buckets = defaultdict(int)
        for r in rows:
            risk = r.get("risk_multiple")
            if risk is None:
                buckets["unknown"] += 1
            else:
                bucket = f"{int(risk)}R"
                buckets[bucket] += 1
        return {k: v for k, v in sorted(buckets.items())}

    def missed_winner_analysis(self) -> Dict[str, Any]:
        rows = self.trades()
        processed = [r for r in rows if r.get("outcome") == "missed_winner"]
        return {
            "count": len(processed),
            "examples": [r.get("symbol") for r in processed[:5]],
        }

    def filtered_loser_analysis(self) -> Dict[str, Any]:
        rows = self.trades()
        filtered = [r for r in rows if r.get("outcome") == "filtered_loser"]
        return {
            "count": len(filtered),
            "symbols": list({r.get("symbol") for r in filtered}),
        }

    def capital_efficiency(self, rows: Optional[List[Dict[str, Any]]] = None) -> float:
        rows = rows or self.trades()
        efficiencies = [self._safe_float(r.get("capital_efficiency")) for r in rows if r.get("capital_efficiency") is not None]
        return self._safe_avg(efficiencies)

    def generate_report(self) -> Dict[str, Any]:
        report = {
            "summary": self.performance_report(),
            "symbol_stats": self.symbol_stats(),
            "strategy_stats": self.strategy_performance(),
            "ticker_stats": self.ticker_performance(),
            "time_of_day_stats": self.time_of_day_performance(),
            "regime_stats": self.regime_performance(),
            "risk_distribution": self.risk_distribution(),
            "missed_winners": self.missed_winner_analysis(),
            "filtered_losers": self.filtered_loser_analysis(),
        }
        logger.info("Generated analytics report with %s sections", len(report))
        return report

    def _safe_float(self, value: Any) -> float:
        try:
            return float(value)
        except (TypeError, ValueError):
            return 0.0

    def _safe_avg(self, values: List[Any]) -> float:
        numbers = [self._safe_float(v) for v in values if v is not None]
        if not numbers:
            return 0.0
        return sum(numbers) / len(numbers)

    def _win_rate(self, rows: List[Dict[str, Any]]) -> float:
        if not rows:
            return 0.0
        winners = sum(1 for r in rows if self._safe_float(r.get("pnl")) > 0)
        return winners / len(rows)

    def _profit_factor(self, rows: List[Dict[str, Any]]) -> float:
        wins = sum(self._safe_float(r.get("pnl")) for r in rows if self._safe_float(r.get("pnl")) > 0)
        losses = abs(sum(self._safe_float(r.get("pnl")) for r in rows if self._safe_float(r.get("pnl")) < 0))
        return wins / losses if losses > 0 else (wins if wins > 0 else 0.0)

    def _average_r(self, rows: List[Dict[str, Any]]) -> float:
        r_values = [self._safe_float(r.get("risk_multiple")) for r in rows if r.get("risk_multiple") is not None]
        return self._safe_avg(r_values)

    def _expectancy(self, rows: List[Dict[str, Any]]) -> float:
        wins = [self._safe_float(r.get("pnl")) for r in rows if self._safe_float(r.get("pnl")) > 0]
        losses = [self._safe_float(r.get("pnl")) for r in rows if self._safe_float(r.get("pnl")) < 0]
        win_rate = self._win_rate(rows)
        avg_win = self._safe_avg(wins)
        avg_loss = abs(self._safe_avg(losses))
        return win_rate * avg_win - (1 - win_rate) * avg_loss

    def _max_drawdown(self, rows: List[Dict[str, Any]]) -> float:
        pnl_series = [self._safe_float(r.get("pnl")) for r in rows]
        if not pnl_series:
            return 0.0
        cumulative = 0.0
        peak = 0.0
        max_dd = 0.0
        for pnl in pnl_series:
            cumulative += pnl
            peak = max(peak, cumulative)
            max_dd = min(max_dd, cumulative - peak)
        return abs(max_dd)

    def _sharpe_ratio(self, rows: List[Dict[str, Any]]) -> float:
        returns = [self._safe_float(r.get("pnl")) for r in rows]
        if not returns:
            return 0.0
        avg_return = self._safe_avg(returns)
        variance = self._safe_avg([(r - avg_return) ** 2 for r in returns])
        stdev = variance ** 0.5
        return (avg_return / stdev * (252 ** 0.5)) if stdev > 0 else 0.0

    def _avg_duration(self, rows: List[Dict[str, Any]]) -> float:
        durations = [self._safe_float(r.get("duration_seconds")) for r in rows if r.get("duration_seconds") is not None]
        return self._safe_avg(durations)

    def _extract_hour(self, timestamp: Any) -> str:
        try:
            dt = datetime.fromisoformat(timestamp)
            return str(dt.hour)
        except Exception:
            return "unknown"


if __name__ == "__main__":
    analytics = Analytics()
    import json

    report = analytics.generate_report()
    with open("advanced_analytics.json", "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
    print("Wrote advanced_analytics.json")
