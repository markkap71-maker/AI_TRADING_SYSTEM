"""Execution adapter providing a unified execution abstraction layer.

Supports 'simulator', 'paper' and 'replay' modes. Emits journal, analytics and execution events
via optional callbacks and persists trade records using the `TradeJournal` instance provided.
"""
from typing import Any, Callable, Dict, Optional
from datetime import datetime

from broker_simulator import PaperBroker, ReplayBroker, SimulatorBroker
from journal import TradeJournal


class ExecutionAdapter:
    def __init__(
        self,
        mode: str = "simulator",
        journal: Optional[TradeJournal] = None,
        broker: Optional[Any] = None,
        analytics: Optional[Any] = None,
        research_repo: Optional[Any] = None,
        on_journal_event: Optional[Callable[[Dict[str, Any]], None]] = None,
        on_execution_event: Optional[Callable[[Dict[str, Any]], None]] = None,
        on_analytics_event: Optional[Callable[[Dict[str, Any]], None]] = None,
    ) -> None:
        if mode not in {"simulator", "paper", "replay"}:
            raise ValueError(f"Unsupported execution mode: {mode}")

        self.mode = mode
        self.journal = journal or TradeJournal()
        self.broker = broker or self._create_broker(mode)
        self.analytics = analytics
        self.research_repo = research_repo
        self.on_journal_event = on_journal_event
        self.on_execution_event = on_execution_event
        self.on_analytics_event = on_analytics_event

    def _create_broker(self, mode: str) -> Any:
        if mode == "simulator":
            return SimulatorBroker()
        if mode == "paper":
            return PaperBroker()
        if mode == "replay":
            return ReplayBroker()
        raise ValueError(f"Unsupported broker mode: {mode}")

    def record_evaluation(self, item: Dict[str, Any], run_id: str, strategy: Any) -> str:
        """Persist an evaluation entry and emit events.

        Expects item with keys: 'candidate', 'critic_decision', 'risk_allowed'
        Returns trade id.
        """
        candidate = item.get("candidate", {})
        crit = item.get("critic_decision") or {}

        trade_id = self.journal.log_trade(
            symbol=candidate.get("symbol", ""),
            side="buy",
            qty=1,
            status="reviewed",
            order_id="",
            submitted_at=None,
            filled_at=None,
            notes="evaluation_only",
            strategy=strategy.name,
            strategy_id=getattr(strategy, "identifier", f"{strategy.name}_v{strategy.version}"),
            strategy_version=getattr(strategy, "version", ""),
            score=float(candidate.get("score", 0.0)),
            run_id=run_id,
            risk_result="passed" if item.get("risk_allowed") else "rejected",
            order_result=crit.get("decision", "review") if crit else "review",
            market_context={
                "price": candidate.get("price"),
                "volume": candidate.get("volume"),
                "timestamp": candidate.get("timestamp"),
            },
            entry_reason="hermes_evaluation",
            position_size=1,
            ai_score=float(candidate.get("score", 0.0)),
            critic_score=crit.get("score") if crit else None,
            outcome="not_executed",
            metadata={"critic_decision": crit, "risk_allowed": item.get("risk_allowed")},
        )

        event = {"type": "journal_entry", "trade_id": trade_id, "candidate": candidate, "run_id": run_id}
        if self.on_journal_event:
            try:
                self.on_journal_event(event)
            except Exception:
                pass

        # Emit analytics event even if no analytics engine provided (lightweight summary)
        if self.on_analytics_event:
            try:
                summary = {"trade_id": trade_id, "score": candidate.get("score"), "risk_allowed": item.get("risk_allowed")}
                self.on_analytics_event({"type": "evaluation", "summary": summary})
            except Exception:
                pass

        return trade_id

    def execute_order(self, symbol: str, side: str, qty: int, price: Optional[float] = None, strategy: Optional[Any] = None, run_id: Optional[str] = None) -> Dict[str, Any]:
        """Execute an order through the selected mode/broker. Returns execution result dict.

        - simulator: returns simulated filled order and writes a filled trade record.
        - paper: placeholder for future integration (no-op)
        - replay: no-op
        """
        if self.mode == "simulator":
            result = self.broker.simulate_order(symbol, side, qty, price=price)
            trade_id = self.journal.log_trade(
                symbol=symbol,
                side=side,
                qty=qty,
                status="filled",
                order_id=result.get("order_id"),
                submitted_at=result.get("submitted_at"),
                filled_at=result.get("filled_at"),
                notes="simulated_fill",
                strategy=getattr(strategy, "name", "<simulated>"),
                strategy_version=getattr(strategy, "version", ""),
                score=0.0,
                run_id=run_id,
                risk_result="passed",
                order_result="filled",
                market_context={"price": price, "timestamp": datetime.utcnow().isoformat()},
                entry_reason="simulated_execution",
                outcome="executed",
                metadata={"simulator": True},
            )
            exec_event = {"type": "execution", "order": result, "trade_id": trade_id, "run_id": run_id}
            if self.on_execution_event:
                try:
                    self.on_execution_event(exec_event)
                except Exception:
                    pass
            if self.on_journal_event:
                try:
                    self.on_journal_event(exec_event)
                except Exception:
                    pass
            return {"status": "ok", "order": result, "trade_id": trade_id, "run_id": run_id}

        if self.mode in ("paper", "replay"):
            return {"status": "skipped", "reason": f"mode {self.mode} does not execute live orders in this adapter"}

        return {"status": "error", "reason": "unknown mode"}
