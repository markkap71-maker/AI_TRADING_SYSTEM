"""Simple simulator broker to emulate order lifecycle for testing and staging."""
import uuid
from datetime import datetime
from typing import Dict, Any


class BrokerInterface:
    def simulate_order(self, symbol: str, side: str, qty: int, price: float = None) -> Dict[str, Any]:
        raise NotImplementedError()


class SimulatorBroker(BrokerInterface):
    def __init__(self):
        self.orders = {}

    def simulate_order(self, symbol: str, side: str, qty: int, price: float = None) -> Dict[str, Any]:
        order_id = f"sim-{uuid.uuid4().hex[:8]}"
        now = datetime.utcnow().isoformat()
        result = {
            "order_id": order_id,
            "symbol": symbol,
            "side": side,
            "qty": qty,
            "price": price,
            "status": "filled",
            "submitted_at": now,
            "filled_at": now,
            "filled_qty": qty,
            "pnl": None,
        }
        self.orders[order_id] = result
        return result


class PaperBroker(BrokerInterface):
    def simulate_order(self, symbol: str, side: str, qty: int, price: float = None) -> Dict[str, Any]:
        now = datetime.utcnow().isoformat()
        return {
            "order_id": f"paper-{uuid.uuid4().hex[:8]}",
            "symbol": symbol,
            "side": side,
            "qty": qty,
            "price": price,
            "status": "paper",
            "submitted_at": now,
            "filled_at": None,
            "filled_qty": 0,
            "pnl": None,
        }


class ReplayBroker(BrokerInterface):
    def simulate_order(self, symbol: str, side: str, qty: int, price: float = None) -> Dict[str, Any]:
        now = datetime.utcnow().isoformat()
        return {
            "order_id": f"replay-{uuid.uuid4().hex[:8]}",
            "symbol": symbol,
            "side": side,
            "qty": qty,
            "price": price,
            "status": "replay",
            "submitted_at": now,
            "filled_at": None,
            "filled_qty": 0,
            "pnl": None,
        }
