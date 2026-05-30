import os
import uuid
from typing import Optional
from dotenv import load_dotenv
from config import ALPACA_API_KEY, ALPACA_SECRET_KEY

load_dotenv()


def _format_timestamp(value: object) -> Optional[str]:
    if value is None:
        return None
    if hasattr(value, "isoformat"):
        return value.isoformat()
    return str(value)


class OrderExecutor:
    def __init__(self, api_key: Optional[str] = ALPACA_API_KEY, secret_key: Optional[str] = ALPACA_SECRET_KEY):
        self.api_key = api_key
        self.secret_key = secret_key
        self.client = None
        self.paper_mode = True
        if api_key and secret_key:
            try:
                from alpaca.trading.client import TradingClient
                self.client = TradingClient(api_key, secret_key, paper=True)
            except Exception:
                self.client = None

    def buy_market(self, symbol: str, qty: int):
        if self.client is None:
            # Simulated paper execution and journal evidence for testing or offline operation.
            simulated_order_id = f"sim-{uuid.uuid4().hex[:8]}"
            return {
                "order_id": simulated_order_id,
                "symbol": symbol,
                "qty": qty,
                "status": "simulated",
                "submitted_at": _format_timestamp(None),
                "filled_at": _format_timestamp(None),
                "filled_avg_price": None,
                "filled_qty": 0,
                "order_type": "market",
                "time_in_force": "day",
                "raw": None,
            }

        from alpaca.trading.requests import MarketOrderRequest
        from alpaca.trading.enums import OrderSide, TimeInForce

        order_request = MarketOrderRequest(
            symbol=symbol,
            qty=qty,
            side=OrderSide.BUY,
            time_in_force=TimeInForce.DAY,
        )
        order = self.client.submit_order(order_data=order_request)
        raw_order_id = getattr(order, "id", None) or getattr(order, "order_id", None)
        order_id = str(raw_order_id) if raw_order_id is not None else None
        status = getattr(order, "status", "unknown")
        return {
            "order_id": order_id,
            "symbol": symbol,
            "qty": qty,
            "status": str(status),
            "submitted_at": _format_timestamp(getattr(order, "submitted_at", None)),
            "filled_at": _format_timestamp(getattr(order, "filled_at", None)),
            "filled_avg_price": getattr(order, "filled_avg_price", None),
            "filled_qty": getattr(order, "filled_qty", None),
            "order_type": getattr(order, "order_type", None),
            "time_in_force": getattr(order, "time_in_force", None),
            "raw": order,
        }


if __name__ == "__main__":
    executor = OrderExecutor()
    print("Last 20 orders from Alpaca paper trading:")
    orders = executor.client.get_orders()
    for order in orders[:20]:
        print("--------------------")
        print("Symbol:", getattr(order, "symbol", None))
        print("Side:", getattr(order, "side", None))
        print("Qty:", getattr(order, "qty", None))
        print("Status:", getattr(order, "status", None))
        print("Submitted at:", getattr(order, "submitted_at", None))
        print("Filled at:", getattr(order, "filled_at", None))
        print("Filled qty:", getattr(order, "filled_qty", None))
        print("Order type:", getattr(order, "order_type", None))
        print("Time in force:", getattr(order, "time_in_force", None))
