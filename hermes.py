"""Hermes foundation for autonomous research and proposal generation."""
import logging
import uuid
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Dict, List, Optional

from analytics import Analytics
from critic_adapter import CriticAdapter
from experiment_lab import ExperimentLab
from failure_intelligence import FailureIntelligence
from journal import TradeJournal
from knowledge_graph import KnowledgeGraph
from lifecycle_engine import LifecycleEngine
from reporting import ReportArchive
from replay_validation import ReplayValidationEngine
from research_storage import ResearchRepository
from strategy_registry import StrategyRegistry

logger = logging.getLogger(__name__)


@dataclass
class HermesProposal:
    id: str
    title: str
    description: str
    created_at: str
    source: str
    metrics: Dict[str, Any] = field(default_factory=dict)
    status: str = "draft"
    rationale: str = ""
    tags: List[str] = field(default_factory=list)


class HermesAnalyzer:
    """Hermes analyzes evidence and creates actionable research proposals."""

    def __init__(self, db: Optional[Any] = None):
        self.registry = StrategyRegistry()
        self.journal = TradeJournal(db=db)
        self.analytics = Analytics(db=self.journal.db)
        self.critic = CriticAdapter(db=self.journal.db)
        self.replay = ReplayValidationEngine(db=self.journal.db)
        self.experiments = ExperimentLab()
        self.graph = KnowledgeGraph()
        self.failure_intel = FailureIntelligence()
        self.report_archive = ReportArchive()
        self.research_repo = ResearchRepository()
        self.lifecycle = LifecycleEngine()

    def discover_weaknesses(self) -> List[HermesProposal]:
        proposals: List[HermesProposal] = []
        summary = self.analytics.performance_report()
        logger.debug("Hermes summary metrics: %s", summary)

        if summary["win_rate"] < 0.4:
            proposals.append(self._proposal(
                title="Review low win rate signals",
                description="Observed win rate below 40%; propose hypothesis to tighten signal filters.",
                source="performance_analysis",
                metrics={"win_rate": summary["win_rate"]},
                tags=["win_rate", "signal_quality"],
            ))

        if summary["drawdown"] > 2.0:
            proposals.append(self._proposal(
                title="Investigate drawdown drivers",
                description="Large adverse drawdowns suggest risk controls may be too weak.",
                source="risk_analysis",
                metrics={"drawdown": summary["drawdown"]},
                tags=["drawdown", "risk"],
            ))

        if summary["profit_factor"] < 1.2:
            proposals.append(self._proposal(
                title="Audit strategy profit factor",
                description="Profit factor below 1.2 indicates losses are too large relative to winners.",
                source="strategy_analysis",
                metrics={"profit_factor": summary["profit_factor"]},
                tags=["profit_factor", "performance"],
            ))

        return proposals

    def evaluate_strategy(self, strategy_name: str, strategy_version: str) -> Dict[str, Any]:
        audit = self.critic.audit_strategy(strategy_name, strategy_version)
        logger.info("Hermes strategy audit: %s", audit)
        return audit

    def generate_proposals(self) -> List[HermesProposal]:
        return self.discover_weaknesses()

    def run_research_cycle(self) -> Dict[str, Any]:
        self.lifecycle.record_stage("hermes_initialized", "pass", "Hermes research cycle initialized")

        summary = self.analytics.performance_report()
        strategy_performance = self.analytics.strategy_performance()
        failure_report = self.failure_intel.build_failure_report(self.journal.query_trades())
        strategy_audits = self._audit_active_strategies()
        replay_validations = self._run_replay_validations()
        proposals = self.generate_proposals()
        experiment_ids = self._create_experiments_from_proposals(proposals)

        report = {
            "generated_at": datetime.utcnow().isoformat(),
            "summary": summary,
            "strategy_performance": strategy_performance,
            "failure_report": failure_report,
            "strategy_audits": strategy_audits,
            "replay_validations": [validation.__dict__ for validation in replay_validations],
            "proposals": [proposal.__dict__ for proposal in proposals],
            "experiment_ids": experiment_ids,
            "lifecycle": self.lifecycle.states,
        }

        report_id = self.report_archive.archive_report(
            report_type="hermes_research_cycle",
            content=report,
            metadata={
                "proposal_count": len(proposals),
                "strategy_count": len(self.registry.active_definitions()),
            },
        )

        self.research_repo.archive("hermes_review", report, {"report_id": report_id, "proposal_count": len(proposals)})
        self._register_graph_entries(report_id, proposals, strategy_audits, replay_validations)
        self.lifecycle.record_stage("hermes_completed", "pass", f"Hermes research cycle archived as {report_id}")

        return {"report_id": report_id, "report": report}

    def _audit_active_strategies(self) -> List[Dict[str, Any]]:
        audits: List[Dict[str, Any]] = []
        for strategy_def in self.registry.active_definitions():
            audit = self.critic.audit_strategy(strategy_def.name, strategy_def.version)
            audits.append(audit)
            self.registry.record_validation_result(
                strategy_def.name,
                strategy_def.version,
                "critic_audit",
                audit,
            )
        return audits

    def _run_replay_validations(self) -> List[Any]:
        validations: List[Any] = []
        active = self.registry.active_definitions()
        if len(active) >= 2:
            validations.append(self.replay.compare_strategy(active[0].name, active[1].name))
        else:
            validations.append(self.replay.review_hypothesis(
                "active_strategy_sample",
                lambda trades: len(trades) > 0,
            ))
        return validations

    def _create_experiments_from_proposals(self, proposals: List[HermesProposal]) -> List[str]:
        experiment_ids: List[str] = []
        primary = self.registry.default_strategy()
        strategy_name = primary.name if primary else "unknown"
        strategy_version = primary.version if primary else "0.0"

        for proposal in proposals:
            experiment_id = self.experiments.propose_experiment(
                title=proposal.title,
                reason=proposal.description,
                expected_benefit="Use evidence from Hermes to validate a refinement or control hypothesis.",
                strategy=strategy_name,
                strategy_version=strategy_version,
                metadata={"proposal_id": proposal.id, "source": proposal.source},
            )
            experiment_ids.append(experiment_id)
            self.graph.add_node(
                f"proposal:{proposal.id}",
                "proposal",
                {
                    "title": proposal.title,
                    "source": proposal.source,
                    "status": proposal.status,
                    "metrics": proposal.metrics,
                },
            )
        return experiment_ids

    def _register_graph_entries(self, report_id: str, proposals: List[HermesProposal], strategy_audits: List[Dict[str, Any]], replay_validations: List[Any]) -> None:
        self.graph.add_node(report_id, "research_report", {"created_at": datetime.utcnow().isoformat()})

        for strategy_def in self.registry.active_definitions():
            node_id = f"strategy:{strategy_def.identifier}"
            self.graph.add_node(node_id, "strategy", {
                "name": strategy_def.name,
                "version": strategy_def.version,
                "description": strategy_def.description,
            })
            self.graph.add_edge(report_id, node_id, "evaluates")

        for audit in strategy_audits:
            audit_id = f"audit:{audit.get('strategy')}:{audit.get('strategy_version')}"
            self.graph.add_node(audit_id, "audit", audit)
            self.graph.add_edge(report_id, audit_id, "includes")

        for validation in replay_validations:
            validation_id = f"validation:{validation.label}"
            self.graph.add_node(validation_id, "validation", validation.__dict__)
            self.graph.add_edge(report_id, validation_id, "includes")

        for proposal in proposals:
            node_id = f"proposal:{proposal.id}"
            self.graph.add_edge(report_id, node_id, "propagates")

    def _proposal(
        self,
        title: str,
        description: str,
        source: str,
        metrics: Dict[str, Any],
        tags: Optional[List[str]] = None,
    ) -> HermesProposal:
        return HermesProposal(
            id=str(uuid.uuid4()),
            title=title,
            description=description,
            created_at=datetime.utcnow().isoformat(),
            source=source,
            metrics=metrics,
            tags=tags or [],
        )


if __name__ == "__main__":
    from logging_config import configure_logging
    configure_logging()

    analyzer = HermesAnalyzer()
    result = analyzer.run_research_cycle()
    import json

    print(json.dumps(result, indent=2))
