"""Critic adapter for decision validation and risk assessment.

The critic evaluates candidate trades, hypotheses, replay conclusions, strategy mutations, and experiment outcomes.
"""
import logging
from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, Any, Optional, List

from database import DatabaseManager
from research_storage import ResearchRepository

logger = logging.getLogger(__name__)


@dataclass
class CriticReport:
    stage: str
    decision: str
    rationale: str
    recommendation: str
    risk_level: str
    category: str
    metadata: Dict[str, Any] = field(default_factory=dict)
    created_at: str = field(default_factory=lambda: datetime.utcnow().isoformat())

    def as_dict(self) -> Dict[str, Any]:
        return {
            "stage": self.stage,
            "decision": self.decision,
            "rationale": self.rationale,
            "recommendation": self.recommendation,
            "risk_level": self.risk_level,
            "category": self.category,
            "metadata": self.metadata,
            "created_at": self.created_at,
        }


class CriticAdapter:
    """Mock critic that validates trade decisions and research outputs."""

    def __init__(self, db: Optional[DatabaseManager] = None):
        self.db = db or DatabaseManager()
        self.repository = ResearchRepository()

    def review_candidate(
        self,
        symbol: str,
        strategy: str,
        strategy_version: str,
        score: float,
        risk_result: str,
        market_context: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        market_context = market_context or {}
        logger.debug("Reviewing candidate %s %s score=%s", symbol, strategy, score)
        report = self._run_checks(symbol, strategy, strategy_version, score, risk_result, market_context)
        self._archive_review("candidate_review", report.as_dict(), {
            "symbol": symbol,
            "strategy": strategy,
            "strategy_version": strategy_version,
            "score": score,
            "risk_result": risk_result,
        })
        logger.debug("Critic decision: %s", report.as_dict())
        return report.as_dict()

    def review_hypothesis(self, hypothesis: str, assumptions: List[str], evidence: Dict[str, Any]) -> Dict[str, Any]:
        issues = []
        if self._detect_weak_sample_size(evidence):
            issues.append("weak_sample_size")
        if self._detect_survivorship_bias(evidence):
            issues.append("survivorship_bias")
        if self._detect_unsupported_assumptions(assumptions, evidence):
            issues.append("unsupported_assumptions")

        decision = "review" if issues else "approve"
        rationale = "; ".join(issues) if issues else "Hypothesis assumptions are supported by available evidence."
        recommendation = "Refine hypothesis assumptions and increase sample coverage." if issues else "Proceed with controlled validation."
        report = CriticReport(
            stage="hypothesis_review",
            decision=decision,
            rationale=rationale,
            recommendation=recommendation,
            risk_level="medium" if issues else "low",
            category="hypothesis",
            metadata={"hypothesis": hypothesis, "issues": issues, "assumptions": assumptions},
        )
        self._archive_review("hypothesis_review", report.as_dict(), evidence)
        return report.as_dict()

    def review_replay_result(self, label: str, replay_data: Dict[str, Any]) -> Dict[str, Any]:
        issues = []
        if self._detect_lookahead_bias(replay_data):
            issues.append("lookahead_bias")
        if self._detect_survivorship_bias(replay_data):
            issues.append("survivorship_bias")
        if self._detect_weak_sample_size(replay_data):
            issues.append("weak_sample_size")

        decision = "reject" if issues else "approve"
        rationale = "; ".join(issues) if issues else "Replay conclusions appear robust under available validation checks."
        recommendation = "Address replay biases before accepting results." if issues else "Accept replay findings for further validation."
        report = CriticReport(
            stage="replay_review",
            decision=decision,
            rationale=rationale,
            recommendation=recommendation,
            risk_level="high" if "lookahead_bias" in issues else "medium" if issues else "low",
            category="replay",
            metadata={"label": label, "issues": issues, **replay_data},
        )
        self._archive_review("replay_review", report.as_dict(), replay_data)
        return report.as_dict()

    def review_strategy_mutation(
        self,
        strategy_name: str,
        old_version: str,
        new_version: str,
        change_log: List[Dict[str, Any]],
        sample_summary: Dict[str, Any],
    ) -> Dict[str, Any]:
        issues = []
        if self._detect_overfitting(strategy_name, sample_summary):
            issues.append("overfitting")
        if self._detect_weak_sample_size(sample_summary):
            issues.append("weak_sample_size")
        decision = "review" if issues else "approve"
        rationale = "; ".join(issues) if issues else "Mutation appears reasonable given sample summary."
        recommendation = "Expand validation sample before wider rollout." if issues else "Continue monitoring mutation performance."
        report = CriticReport(
            stage="strategy_mutation_review",
            decision=decision,
            rationale=rationale,
            recommendation=recommendation,
            risk_level="medium" if issues else "low",
            category="strategy_mutation",
            metadata={
                "strategy": strategy_name,
                "old_version": old_version,
                "new_version": new_version,
                "change_log": change_log,
                "sample_summary": sample_summary,
            },
        )
        self._archive_review("strategy_mutation_review", report.as_dict(), report.metadata)
        return report.as_dict()

    def review_experiment_result(self, experiment: Dict[str, Any]) -> Dict[str, Any]:
        issues = []
        if self._detect_weak_sample_size(experiment):
            issues.append("weak_sample_size")
        if experiment.get("status") != "completed":
            issues.append("incomplete_experiment")
        if experiment.get("critic_result", {}).get("decision") == "reject":
            issues.append("critic_disagreement")

        decision = "reject" if "reject" in experiment.get("critic_result", {}).get("decision", "") or issues else "review" if issues else "approve"
        rationale = "; ".join(issues) if issues else "Experiment result appears consistent with evaluation criteria."
        recommendation = "Investigate experiment issues and repeat validation." if issues else "Promote experiment findings to next improvement cycle."
        report = CriticReport(
            stage="experiment_review",
            decision=decision,
            rationale=rationale,
            recommendation=recommendation,
            risk_level="high" if any(i in issues for i in ["weak_sample_size", "critic_disagreement"]) else "medium" if issues else "low",
            category="experiment",
            metadata={
                "experiment_id": experiment.get("experiment_id"),
                "status": experiment.get("status"),
                "parameter_changed": experiment.get("parameter_changed"),
                "expected_outcome": experiment.get("expected_outcome"),
                "replay_result": experiment.get("replay_result"),
                "critic_result": experiment.get("critic_result"),
            },
        )
        self._archive_review("experiment_review", report.as_dict(), experiment)
        return report.as_dict()

    def _run_checks(
        self,
        symbol: str,
        strategy: str,
        strategy_version: str,
        score: float,
        risk_result: str,
        market_context: Dict[str, Any],
    ) -> CriticReport:
        if score < 1:
            return CriticReport(
                stage="candidate_review",
                decision="reject",
                rationale="Score below threshold (< 1)",
                recommendation="Increase market context or improve scoring",
                risk_level="high",
                category="trade_decision",
                metadata={"symbol": symbol, "strategy": strategy, "strategy_version": strategy_version, "score": score},
            )

        if (risk_result or "").lower() != "passed":
            return CriticReport(
                stage="candidate_review",
                decision="reject",
                rationale=f"Risk check failed: {risk_result}",
                recommendation="Investigate risk violations",
                risk_level="high",
                category="trade_decision",
                metadata={"risk_result": risk_result},
            )

        strategy_trades = self.db.query("trades", filters={"strategy": strategy})
        if strategy_trades:
            avg_score = sum((t.get("score") or 0) for t in strategy_trades) / len(strategy_trades)
            if score < avg_score * 0.5:
                return CriticReport(
                    stage="candidate_review",
                    decision="review",
                    rationale=f"Score {score} is significantly below avg {avg_score:.2f}",
                    recommendation="May warrant manual review",
                    risk_level="medium",
                    category="trade_decision",
                    metadata={"avg_score": avg_score, "score": score},
                )

        if not market_context or not market_context.get("price"):
            return CriticReport(
                stage="candidate_review",
                decision="review",
                rationale="Incomplete market context",
                recommendation="Ensure market data is fresh",
                risk_level="low",
                category="trade_decision",
                metadata={"market_context": market_context},
            )

        if self._detect_potential_overfitting(strategy, symbol):
            return CriticReport(
                stage="candidate_review",
                decision="review",
                rationale="Strategy exhibits potential overfitting risk",
                recommendation="Collect broader market samples before executing more trades",
                risk_level="medium",
                category="trade_decision",
                metadata={"symbol": symbol, "strategy": strategy},
            )

        if self._detect_data_leakage(market_context):
            return CriticReport(
                stage="candidate_review",
                decision="reject",
                rationale="Market context appears inconsistent with historical sampling",
                recommendation="Validate data source and time alignment",
                risk_level="high",
                category="trade_decision",
                metadata={"market_context": market_context},
            )

        return CriticReport(
            stage="candidate_review",
            decision="approve",
            rationale="Score and risk checks passed; market context valid",
            recommendation="Execute trade",
            risk_level="low",
            category="trade_decision",
            metadata={"symbol": symbol, "strategy": strategy, "strategy_version": strategy_version, "score": score},
        )

    def audit_strategy(self, strategy: str, strategy_version: str) -> Dict[str, Any]:
        trades = self.db.query("trades", filters={"strategy": strategy, "strategy_version": strategy_version})
        total = len(trades)
        avg_score = sum((t.get("score") or 0) for t in trades) / total if total else 0.0
        win_rate = sum(1 for t in trades if (t.get("pnl") or 0) > 0) / total if total else 0.0
        logger.info("Audit strategy %s v%s: total=%s win_rate=%.2f", strategy, strategy_version, total, win_rate)
        result = {
            "strategy": strategy,
            "strategy_version": strategy_version,
            "sample_size": total,
            "avg_score": avg_score,
            "win_rate": win_rate,
            "notes": "Review sample size and overfitting risk if sample < 20.",
        }
        self._archive_review("strategy_audit", result, {"strategy": strategy, "strategy_version": strategy_version})
        return result

    def _detect_overfitting(self, strategy: str, sample_info: Any) -> bool:
        if isinstance(sample_info, dict):
            size = sample_info.get("sample_size") or sample_info.get("sample_count")
            scores = sample_info.get("recent_scores")
            if size and size < 20:
                return False
            if isinstance(scores, list) and len(set(scores)) == 1 and len(scores) >= 10:
                return True
            return False
        trades = self.db.query("trades", filters={"strategy": strategy})
        if len(trades) < 10:
            return False
        recent_scores = [t.get("score") or 0 for t in trades[-10:]]
        return len(set(recent_scores)) == 1

    def _detect_weak_sample_size(self, sample_info: Any) -> bool:
        if isinstance(sample_info, dict):
            size = sample_info.get("sample_size") or sample_info.get("sample_count")
            return bool(size is not None and size < 20)
        return False

    def _detect_unsupported_assumptions(self, assumptions: List[str], evidence: Dict[str, Any]) -> bool:
        if not assumptions:
            return False
        missing = [a for a in assumptions if a not in evidence or evidence.get(a) in (None, "")]
        return bool(missing)

    def _detect_survivorship_bias(self, replay_data: Dict[str, Any]) -> bool:
        if replay_data.get("universe_size") is None and replay_data.get("sample_size"):
            return True
        return replay_data.get("selection_mode") == "winners_only"

    def _detect_lookahead_bias(self, replay_data: Dict[str, Any]) -> bool:
        return bool(replay_data.get("uses_future_data") or replay_data.get("timestamp_alignment") == "improper")

    def _detect_data_leakage(self, market_context: Dict[str, Any]) -> bool:
        if not market_context:
            return False
        return bool(
            market_context.get("timestamp_alignment") == "improper"
            or market_context.get("data_source_mismatch")
            or market_context.get("market_data_valid") is False
        )

    def _detect_potential_overfitting(self, strategy: str, sample_info: Any) -> bool:
        return self._detect_overfitting(strategy, sample_info)

    def _archive_review(self, record_type: str, content: Dict[str, Any], metadata: Optional[Dict[str, Any]] = None) -> None:
        try:
            self.repository.archive(record_type, content, metadata=metadata)
        except Exception:
            logger.exception("Failed to archive critic review %s", record_type)


if __name__ == "__main__":
    from logging_config import configure_logging
    configure_logging()
    critic = CriticAdapter()
    result = critic.review_candidate(
        symbol="AAPL",
        strategy="OpeningMomentum",
        strategy_version="1.0",
        score=1.5,
        risk_result="passed",
        market_context={"price": 150.0, "volume": 1000000},
    )
    import json

    print(json.dumps(result, indent=2))
