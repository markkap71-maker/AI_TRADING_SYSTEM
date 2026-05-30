import logging
from typing import Dict, List

from logging_config import configure_logging
from scanner import scan_symbols
from risk import choose_quantity, allow_live_orders
from orders import OrderExecutor
from journal import TradeJournal
from strategy import StrategyFactory
from strategy_registry import StrategyRegistry
from risk_tracker import RiskTracker
from critic_adapter import CriticAdapter
from datetime import datetime
import uuid

configure_logging()
logger = logging.getLogger(__name__)


def select_best_candidate(scored_candidates: List[Dict[str, object]]) -> Dict[str, object]:
    return max(scored_candidates, key=lambda item: (item["score"], item["volume"], item["price"]))


def main() -> None:
    logger.info("Starting paper trading pipeline")

    registry = StrategyRegistry()
    strategy_def = registry.default_strategy()
    if strategy_def is None:
        logger.warning("No active strategy registered.")
        logger.info("PIPELINE FINISHED")
        return

    strategy = StrategyFactory.create_from_definition(strategy_def.__dict__)
    logger.info("Using strategy: %s", strategy.identifier)

    candidates = scan_symbols()
    if not candidates:
        logger.warning("No candidates found in scanner.")
        logger.info("PIPELINE FINISHED")
        return

    scored = strategy.score_candidates(candidates)
    selected = [item for item in scored if item["score"] >= 1]
    if not selected:
        logger.info("No candidate passed scoring threshold.")
        logger.info("PIPELINE FINISHED")
        return

    best = select_best_candidate(selected)
    logger.info("Best candidate: %s", best)

    qty = choose_quantity(best["symbol"])
    if not allow_live_orders():
        logger.info("Confirmed paper trading mode only.")

    # Prepare journal and run_id before execution so risk checks can inspect history
    journal = TradeJournal()
    run_id = f"run-{datetime.utcnow().strftime('%Y%m%dT%H%M%S')}-{uuid.uuid4().hex[:8]}"
    rt = RiskTracker(db=journal.db)
    if not rt.can_execute(best["symbol"], run_id, max_per_run=1):
        logger.warning("Risk check failed for %s under run %s. Skipping order.", best["symbol"], run_id)
        journal.log_trade(
            symbol=best["symbol"],
            side="buy",
            qty=qty,
            status="rejected",
            order_id="",
            submitted_at=None,
            filled_at=None,
            notes="risk_rejected",
            strategy=strategy.name,
            strategy_id=strategy.identifier,
            strategy_version=strategy.version,
            score=float(best.get("score", 0.0)),
            run_id=run_id,
            risk_result="rejected",
            order_result="n/a",
            market_context={
                "price": best.get("price"),
                "volume": best.get("volume"),
                "timestamp": best.get("timestamp"),
            },
            entry_reason="risk_filter",
            position_size=qty,
            ai_score=float(best.get("score", 0.0)),
            risk_score=0.0,
            outcome="rejected",
        )
        journal.close()
        logger.info("PIPELINE FINISHED")
        return

    # Consult the critic before execution
    critic = CriticAdapter(db=journal.db)
    market_context = {
        "price": best.get("price"),
        "volume": best.get("volume"),
        "timestamp": best.get("timestamp"),
    }
    critic_decision = critic.review_candidate(
        symbol=best["symbol"],
        strategy=strategy.name,
        strategy_version=strategy.version,
        score=float(best.get("score", 0.0)),
        risk_result="passed",
        market_context=market_context,
    )
    logger.info("Critic review: %s", critic_decision["decision"])
    if critic_decision["decision"] == "reject":
        logger.warning("Critic rejected trade: %s", critic_decision["rationale"])
        journal.log_trade(
            symbol=best["symbol"],
            side="buy",
            qty=qty,
            status="rejected",
            order_id="",
            submitted_at=None,
            filled_at=None,
            notes=critic_decision["rationale"],
            strategy=strategy.name,
            strategy_id=strategy.identifier,
            strategy_version=strategy.version,
            score=float(best.get("score", 0.0)),
            run_id=run_id,
            risk_result="passed",
            order_result="critic_rejected",
            market_context=market_context,
            entry_reason="critic_review",
            position_size=qty,
            ai_score=float(best.get("score", 0.0)),
            critic_score=float(best.get("score", 0.0)),
            outcome="rejected",
            metadata={"critic_decision": critic_decision},
        )
        journal.close()
        logger.info("PIPELINE FINISHED")
        return

    executor = OrderExecutor()
    order_result = executor.buy_market(best["symbol"], qty=qty)

    journal.log_trade(
        symbol=best["symbol"],
        side="buy",
        qty=qty,
        status=order_result.get("status", "unknown"),
        order_id=order_result.get("order_id", "unknown"),
        submitted_at=order_result.get("submitted_at"),
        filled_at=order_result.get("filled_at"),
        notes="score>=1",
        strategy=strategy.name,
        strategy_id=strategy.identifier,
        strategy_version=strategy.version,
        score=float(best.get("score", 0.0)),
        run_id=run_id,
        risk_result="passed",
        order_result=str(order_result.get("status", "unknown")),
        market_context=market_context,
        entry_reason="strategy_signal",
        position_size=qty,
        ai_score=float(best.get("score", 0.0)),
        critic_score=float(best.get("score", 0.0)),
        outcome="executed",
        metadata={"critic_decision": critic_decision, "order_result": order_result},
    )
    journal.close()

    logger.info("Order written to journal.")
    logger.info("PIPELINE FINISHED")


if __name__ == "__main__":
    main()
