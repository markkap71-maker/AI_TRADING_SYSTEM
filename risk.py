"""Risk module for paper trading position sizing."""


def choose_quantity(symbol: str) -> int:
    print(f"[risk] Choosing quantity for {symbol}: fixed qty=1")
    return 1


def allow_live_orders() -> bool:
    print("[risk] Live orders are disabled. Paper execution only.")
    return False


class RiskEngine:
    """Compatibility stub for legacy orchestrator imports."""

    def summary(self) -> dict:
        return {
            "status": "paper-only",
            "description": "Risk engine placeholder for legacy orchestrator compatibility.",
        }
