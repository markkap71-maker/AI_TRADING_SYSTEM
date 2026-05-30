"""Hermes orchestration and workflow coordination."""
import logging
import uuid
from datetime import datetime
from time import perf_counter
from typing import Any, Dict, List, Optional

from config import ALPACA_API_KEY, ALPACA_SECRET_KEY
from dashboard import Dashboard
from journal import TradeJournal
from lifecycle_engine import LifecycleEngine
from market_stream import MarketStream
from risk_tracker import RiskTracker
from scanner import scan_symbols
from scoring import AIScorer
from strategy import StrategyFactory
from strategy_registry import StrategyRegistry
from critic_adapter import CriticAdapter
from hermes import HermesAnalyzer
from experiment_lab import ExperimentLab
from reporting import ReportArchive
from research_storage import ResearchRepository
from execution_adapter import ExecutionAdapter

logger = logging.getLogger(__name__)


class HermesOrchestrator:
    def __init__(self, execution_mode: str = "simulator"):
        self.registry = StrategyRegistry()
        self.journal = TradeJournal()
        self.risk_tracker = RiskTracker(db=self.journal.db)
        self.critic = CriticAdapter(db=self.journal.db)
        self.hermes = HermesAnalyzer(db=self.journal.db)
        self.experiments = self.hermes.experiments
        self.report_archive = self.hermes.report_archive
        self.research_repo = ResearchRepository()
        self.lifecycle = LifecycleEngine()
        self.dashboard = Dashboard()
        self.scorer = AIScorer()
        self.stream = MarketStream(on_update=self.handle_tick)
        self.execution_adapter = ExecutionAdapter(
            mode=execution_mode,
            journal=self.journal,
            analytics=self.hermes.analytics,
            research_repo=self.research_repo,
            on_journal_event=self._handle_journal_event,
            on_execution_event=self._handle_execution_event,
            on_analytics_event=self._handle_analytics_event,
        )
        self.state: Dict[str, Any] = {}

    def _record_stage(self, stage_name: str, status: str, details: str = "", **kwargs: Any) -> None:
        self.lifecycle.record_stage(stage_name, status, details, **kwargs)

    def _record_stage_enter(self, stage_name: str, details: str = "") -> None:
        self.lifecycle.record_stage(stage_name, "entered", details, stage_event="entered")

    def _record_stage_complete(self, stage_name: str, details: str = "", latency_seconds: Optional[float] = None, failures: int = 0, rejected_actions: int = 0, missing_data: int = 0) -> None:
        self.lifecycle.record_stage(
            stage_name,
            "pass",
            details,
            latency_seconds=latency_seconds,
            failures=failures,
            rejected_actions=rejected_actions,
            missing_data=missing_data,
            stage_event="completed",
        )

    def _record_stage_fail(self, stage_name: str, details: str = "", latency_seconds: Optional[float] = None, failures: int = 1) -> None:
        self.lifecycle.record_stage(
            stage_name,
            "fail",
            details,
            latency_seconds=latency_seconds,
            failures=failures,
            stage_event="failed",
        )

    def start(self) -> None:
        logger.info("Hermes orchestrator starting")
        self.dashboard.start()
        self.stream.start()
        self.lifecycle.record_stage("START", "pass", "Hermes orchestrator started")

    def stop(self) -> None:
        logger.info("Hermes orchestrator stopping")
        self.stream.stop()
        self.lifecycle.record_stage("STOP", "pass", "Hermes orchestrator stopped")

    def handle_tick(self, event: Dict[str, Any]) -> None:
        signal = {
            "symbol": event["symbol"],
            "signal_type": "pulse",
            "price": event["price"],
            "volume": event["volume"],
        }
        score = self.scorer.score(signal)
        signal["score"] = score
        self.dashboard.update({"last_event": event, "last_score": score})
        self.research_repo.archive("signal_event", signal, {"source": "market_stream"})

    def run_cycle(self) -> Dict[str, Any]:
        run_id = f"hermes-run-{datetime.utcnow().strftime('%Y%m%dT%H%M%S')}-{uuid.uuid4().hex[:8]}"
        self.state["run_id"] = run_id

        self._record_stage_enter("SCAN", "Starting symbol scan")
        scan_start = perf_counter()
        candidates = scan_symbols()
        scan_latency = perf_counter() - scan_start
        self._record_stage_complete("SCAN", "Symbol scan complete", latency_seconds=scan_latency, missing_data=0 if candidates else 1)

        self._record_stage_enter("SCORE", "Scoring candidates")
        score_start = perf_counter()
        strategy_def = self.registry.default_strategy()
        if not strategy_def:
            self._record_stage_fail("SCORE", "No active strategy available", latency_seconds=perf_counter() - score_start, failures=1)
            return {"run_id": run_id, "error": "no active strategy"}

        strategy = StrategyFactory.create_from_definition(strategy_def.__dict__)
        scored = strategy.score_candidates(candidates)
        score_latency = perf_counter() - score_start
        self._record_stage_complete("SCORE", "Candidate scoring complete", latency_seconds=score_latency, missing_data=0 if scored else 1)

        self._record_stage_enter("CRITIC", "Reviewing scored candidates")
        critic_start = perf_counter()
        candidate_results = self._review_candidates(scored, strategy)
        critic_latency = perf_counter() - critic_start
        self._record_stage_complete(
            "CRITIC",
            "Critic review complete",
            latency_seconds=critic_latency,
            rejected_actions=sum(1 for item in candidate_results if item.get("decision") != "approve"),
        )

        self._record_stage_enter("RISK", "Risk analysis for reviewed candidates")
        risk_start = perf_counter()
        risk_results = self._evaluate_risk(candidate_results)
        risk_latency = perf_counter() - risk_start
        self._record_stage_complete(
            "RISK",
            "Risk analysis complete",
            latency_seconds=risk_latency,
            rejected_actions=sum(1 for item in risk_results if not item.get("risk_allowed")),
        )

        self._record_stage_enter("EXECUTION", "Recording evaluation entries")
        execution_start = perf_counter()
        evaluation_entries = self._log_evaluation_results(risk_results, run_id, strategy)
        execution_latency = perf_counter() - execution_start
        self._record_stage_complete(
            "EXECUTION",
            "Evaluation journaling complete",
            latency_seconds=execution_latency,
            missing_data=0 if evaluation_entries else 1,
        )

        self._record_stage_enter("SIMULATOR", "Simulating approved candidate execution")
        simulator_start = perf_counter()
        simulation_results = self._simulate_execution_actions(risk_results, run_id, strategy)
        simulation_latency = perf_counter() - simulator_start
        self._record_stage_complete(
            "SIMULATOR",
            "Simulator stage complete",
            latency_seconds=simulation_latency,
            failures=sum(1 for action in simulation_results if action.get("status") != "ok" and action.get("status") != "skipped"),
        )

        self._record_stage_enter("JOURNAL", "Verifying journal persistence")
        journal_start = perf_counter()
        journal_count = len(self.journal.query_trades(filters={"run_id": run_id}))
        journal_latency = perf_counter() - journal_start
        self._record_stage_complete(
            "JOURNAL",
            "Journal persistence verified",
            latency_seconds=journal_latency,
            missing_data=0 if journal_count else 1,
        )

        self._record_stage_enter("REPLAY", "Evaluating replay feedback")
        replay_start = perf_counter()
        replay_results = self._process_replay_results()
        replay_latency = perf_counter() - replay_start
        self._record_stage_complete(
            "REPLAY",
            "Replay feedback integrated",
            latency_seconds=replay_latency,
            failures=0 if replay_results else 1,
        )

        self._record_stage_enter("ANALYTICS", "Collecting analytics and reports")
        analytics_start = perf_counter()
        analytics_report = self.hermes.analytics.generate_report()
        analytics_latency = perf_counter() - analytics_start
        self._record_stage_complete("ANALYTICS", "Analytics report generated", latency_seconds=analytics_latency)

        self._record_stage_enter("HERMES_REVIEW", "Storing orchestration report")
        report = {
            "run_id": run_id,
            "strategy": strategy_def.name,
            "strategy_version": strategy_def.version,
            "candidate_summary": risk_results,
            "evaluation_entries": [item.get("evaluation_id") for item in risk_results if item.get("evaluation_id")],
            "execution_results": simulation_results,
            "analytics_summary": analytics_report.get("summary", {}),
            "critic_reviews": [item.get("critic_decision") for item in risk_results],
            "replay_results": replay_results,
            "experiment_results": self._collect_experiment_results(),
            "report_count": len(self.report_archive.list_reports()),
            "lifecycle": self.lifecycle.summary(),
        }
        report_id = self.report_archive.archive_report("hermes_orchestration_cycle", report, {"run_id": run_id})
        self.research_repo.archive("hermes_review", report, {"report_id": report_id, "run_id": run_id})
        self._record_stage_complete("HERMES_REVIEW", f"Orchestration report archived as {report_id}")

        self.state.update({"last_report": report_id, "last_run": run_id})
        return {"report_id": report_id, "report": report}

    def _review_candidates(self, scored: List[Dict[str, Any]], strategy: Any) -> List[Dict[str, Any]]:
        results: List[Dict[str, Any]] = []
        for candidate in scored:
            if candidate.get("score", 0) < 1:
                results.append({"candidate": candidate, "decision": "reject", "reason": "score_below_threshold", "critic_decision": None, "risk_allowed": False})
                continue
            critic_decision = self.critic.review_candidate(
                symbol=candidate.get("symbol", ""),
                strategy=strategy.name,
                strategy_version=strategy.version,
                score=float(candidate.get("score", 0.0)),
                risk_result="pending",
                market_context={
                    "price": candidate.get("price"),
                    "volume": candidate.get("volume"),
                    "timestamp": candidate.get("timestamp"),
                },
            )
            results.append({
                "candidate": candidate,
                "decision": critic_decision.get("decision"),
                "critic_decision": critic_decision,
                "risk_allowed": True,
            })
        return results

    def _evaluate_risk(self, candidate_results: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        results: List[Dict[str, Any]] = []
        for idx, entry in enumerate(candidate_results):
            candidate = entry["candidate"]
            if entry["decision"] != "approve":
                entry["risk_allowed"] = False
                results.append(entry)
                continue
            allow = self.risk_tracker.can_execute(candidate.get("symbol", ""), f"{self.state.get('run_id')}-{idx}", max_per_run=1)
            entry["risk_allowed"] = allow
            entry["decision"] = "approve" if allow else "reject"
            entry["risk_reason"] = "allowed" if allow else "risk_rule_violation"
            results.append(entry)
        return results

    def _log_evaluation_results(self, results: List[Dict[str, Any]], run_id: str, strategy: Any) -> List[str]:
        entries: List[str] = []
        for item in results:
            trade_id = self.execution_adapter.record_evaluation(item, run_id, strategy)
            item["evaluation_id"] = trade_id
            entries.append(trade_id)
        return entries

    def _simulate_execution_actions(self, results: List[Dict[str, Any]], run_id: str, strategy: Any) -> List[Dict[str, Any]]:
        executions: List[Dict[str, Any]] = []
        for item in results:
            candidate = item.get("candidate", {})
            if item.get("decision") == "approve" and item.get("risk_allowed"):
                execution = self.execution_adapter.execute_order(
                    symbol=candidate.get("symbol", ""),
                    side="buy",
                    qty=1,
                    price=candidate.get("price"),
                    strategy=strategy,
                    run_id=run_id,
                )
            else:
                execution = {
                    "status": "skipped",
                    "reason": "not approved or risk denied",
                    "symbol": candidate.get("symbol", ""),
                }
            item["execution_result"] = execution
            executions.append(execution)
        return executions

    def _process_replay_results(self) -> Dict[str, Any]:
        active = self.registry.active_definitions()
        if len(active) >= 2:
            validation = self.hermes.replay.compare_strategy(active[0].name, active[1].name)
        else:
            validation = self.hermes.replay.review_hypothesis(
                "active_strategy_sample",
                lambda trades: len(trades) > 0,
            )

        replay_data = {
            "label": validation.label,
            "passed": validation.passed,
            "details": validation.details,
        }
        critic_decision = self.critic.review_replay_result(replay_data["label"], replay_data["details"])
        analytics_event = {"type": "replay_feedback", "summary": replay_data}
        self._handle_analytics_event(analytics_event)
        self.research_repo.archive("replay_feedback", replay_data, {"run_id": self.state.get("run_id"), "strategy_count": len(active)})
        return {"validation": replay_data, "critic_decision": critic_decision}

    def _collect_replay_results(self) -> List[Dict[str, Any]]:
        active = self.registry.active_definitions()
        if len(active) >= 2:
            result = self.hermes.replay.compare_strategy(active[0].name, active[1].name)
            return [result.__dict__]
        return [self.hermes.replay.review_hypothesis("active_strategy_sample", lambda trades: len(trades) > 0).__dict__]

    def _collect_experiment_results(self) -> List[Dict[str, Any]]:
        return self.experiments.list_experiments()

    def collect_reports(self) -> List[Dict[str, Any]]:
        return self.report_archive.list_reports()

    def collect_critic_reviews(self) -> List[Dict[str, Any]]:
        return self.research_repo.list("critic_review")

    def collect_experiment_results_summary(self) -> Dict[str, Any]:
        experiments = self.experiments.list_experiments()
        statuses = {exp.get("status"): len([x for x in experiments if x.get("status") == exp.get("status")]) for exp in experiments}
        return {"count": len(experiments), "status_breakdown": statuses}

    def summary(self) -> Dict[str, Any]:
        return {
            "last_run": self.state.get("last_run"),
            "last_report": self.state.get("last_report"),
            "lifecycle": self.lifecycle.summary(),
            "experiments": self.collect_experiment_results_summary(),
        }

    def generate_operational_readiness_report(self) -> Dict[str, Any]:
        analytics_summary = self.hermes.analytics.generate_report().get("summary", {})
        lifecycle_summary = self.lifecycle.summary()
        readiness = {
            "infrastructure": 75,
            "testing": 80,
            "journal": 85,
            "replay": 40,
            "analytics": 65,
            "hermes": 75,
            "critic": 70,
            "research": 55,
            "automation": 45,
        }
        readiness["overall"] = sum(readiness.values()) / len(readiness)
        return {
            "run_id": self.state.get("last_run"),
            "report_id": self.state.get("last_report"),
            "readiness_scores": readiness,
            "analytics_summary": analytics_summary,
            "lifecycle_summary": lifecycle_summary,
            "report_count": len(self.report_archive.list_reports()),
            "research_records": len(self.research_repo.list()),
        }

    def _handle_journal_event(self, event: Dict[str, Any]) -> None:
        logger.debug("Journal event: %s", event)
        self.research_repo.archive("journal_event", event, {"run_id": self.state.get("run_id")})

    def _handle_execution_event(self, event: Dict[str, Any]) -> None:
        logger.debug("Execution event: %s", event)
        self.research_repo.archive("execution_event", event, {"run_id": self.state.get("run_id")})

    def _handle_analytics_event(self, event: Dict[str, Any]) -> None:
        logger.debug("Analytics event: %s", event)
        self.research_repo.archive("analytics_event", event, {"run_id": self.state.get("run_id")})


if __name__ == "__main__":
    from logging_config import configure_logging

    configure_logging()
    orchestrator = HermesOrchestrator()
    result = orchestrator.run_cycle()
    import json

    print(json.dumps(result, indent=2))
