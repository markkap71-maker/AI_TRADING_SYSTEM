"""Order execution and position management."""
import logging
import uuid
from dataclasses import dataclass
from typing import Any, Dict, Optional

from config import ALPACA_API_KEY, ALPACA_SECRET_KEY, PAPER

try:
    from alpaca.trading.client import TradingClient
    from alpaca.trading.requests import MarketOrderRequest
    from alpaca.trading.enums import OrderSide, TimeInForce
except Exception:
    TradingClient = None
    MarketOrderRequest = None
    OrderSide = None
    TimeInForce = None

logger = logging.getLogger(__name__)


def _generate_id() -> str:
    return str(uuid.uuid4())


@dataclass
class OrderResult:
    order_id: str
    symbol: str
    qty: float
    side: str
    price: float
    status: str
    details: Dict[str, Any]


class ExecutionEngine:
    def __init__(self, client: Optional[Any] = None):
        self.client = client
        if self.client is None and TradingClient and ALPACA_API_KEY and ALPACA_SECRET_KEY:
            self.client = TradingClient(ALPACA_API_KEY, ALPACA_SECRET_KEY, paper=PAPER)
        self.orders = {}

    def submit_order(self, symbol: str, qty: float, side: str, limit_price: Optional[float] = None) -> OrderResult:
        logger.info("Submitting order %s %s %s", side, qty, symbol)
        order_id = _generate_id()
        result = OrderResult(
            order_id=order_id,
            symbol=symbol,
            qty=qty,
            side=side,
            price=limit_price or 0.0,
            status="submitted",
            details={"client": bool(self.client)}
        )
        self.orders[order_id] = result
        return result

    def exit_position(self, symbol: str, qty: float, side: str = "sell") -> OrderResult:
        logger.info("Exiting position %s %s", symbol, qty)
        return self.submit_order(symbol, qty, side)

    def cancel_order(self, order_id: str) -> bool:
        if order_id in self.orders:
            logger.info("Cancelling order %s", order_id)
            self.orders[order_id].status = "cancelled"
            return True
        logger.warning("Order %s not found", order_id)
        return False
