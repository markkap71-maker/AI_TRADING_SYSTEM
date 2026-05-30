"""Risk package exports for paper trading."""


def choose_quantity(symbol: str) -> int:
    print(f"[risk] Choosing quantity for {symbol}: fixed qty=1")
    return 1


def allow_live_orders() -> bool:
    print("[risk] Live orders are disabled. Paper execution only.")
    return False
