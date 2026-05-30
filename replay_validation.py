"""Replay validation framework for candidate and strategy backtesting checks."""
import logging
from dataclasses import dataclass
from typing import Any, Callable, Dict, List, Optional

from database import DatabaseManager
from replay_engine import ReplayEngine

logger = logging.getLogger(__name__)


@dataclass
class ReplayValidationResult:
    label: str
    passed: bool
    details: Dict[str, Any]


class ReplayValidationEngine:
    """Framework for validating filters and strategy stability on replay data."""

    def __init__(self, db: Optional[Any] = None):
        self.db = db or DatabaseManager()
        self.replay_engine = ReplayEngine(self.db)

    def evaluate_filter(self, filter_fn: Callable[[Dict[str, Any], Dict[str, Any]], bool], label: str) -> ReplayValidationResult:
        trades = self.replay_engine.load_trades()
        accepted = 0
        rejected = 0
        sample: List[Dict[str, Any]] = []

        for trade in trades:
            candidate = self.replay_engine._extract_candidate(trade)
            if candidate is None:
                continue
            if filter_fn(candidate, trade):
                accepted += 1
                if len(sample) < 5:
                    sample.append({"symbol": trade.get("symbol"), "trade_id": trade.get("trade_id"), "pnl": trade.get("pnl")})
            else:
                rejected += 1

        passed = accepted > 0 and accepted >= rejected
        details = {
            "label": label,
            "accepted": accepted,
            "rejected": rejected,
            "sample_accepted": sample,
        }
        logger.debug("Filter evaluation %s: %s", label, details)
        return ReplayValidationResult(label=label, passed=passed, details=details)

    def compare_strategy(self, strategy_a: str, strategy_b: str) -> ReplayValidationResult:
        trades = self.replay_engine.load_trades()
        baseline = [t for t in trades if t.get("strategy") == strategy_a]
        challenger = [t for t in trades if t.get("strategy") == strategy_b]

        baseline_profit = sum(self._safe_float(t.get("pnl")) for t in baseline)
        challenger_profit = sum(self._safe_float(t.get("pnl")) for t in challenger)

        details = {
            "strategy_a": strategy_a,
            "strategy_b": strategy_b,
            "baseline_profit": baseline_profit,
            "challenger_profit": challenger_profit,
            "baseline_trades": len(baseline),
            "challenger_trades": len(challenger),
        }
        passed = challenger_profit >= baseline_profit
        logger.debug("Strategy compare %s vs %s: %s", strategy_a, strategy_b, details)
        return ReplayValidationResult(label=f"compare_{strategy_a}_vs_{strategy_b}", passed=passed, details=details)

    def review_hypothesis(self, hypothesis: str, validation_fn: Callable[[List[Dict[str, Any]]], bool]) -> ReplayValidationResult:
        trades = self.replay_engine.load_trades()
        passed = validation_fn(trades)
        return ReplayValidationResult(label=hypothesis, passed=passed, details={"trade_count": len(trades)})

    def _safe_float(self, value: Any) -> float:
        try:
            return float(value)
        except (TypeError, ValueError):
            return 0.0


if __name__ == "__main__":
    from logging_config import configure_logging
    configure_logging()

    engine = ReplayValidationEngine()
    result = engine.compare_strategy("OpeningMomentum", "OpeningMomentumV2")
    print(result)
