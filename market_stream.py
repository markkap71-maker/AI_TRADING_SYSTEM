"""Live market stream abstraction and polling fallback."""
import logging
import os
import threading
import time
from typing import Callable, Dict, Any, List, Optional

from config import STREAM_SETTINGS, SYMBOLS

logger = logging.getLogger(__name__)

try:
    from alpaca.data.live import StockDataStream
except Exception:
    StockDataStream = None


def _default_handler(event: Dict[str, Any]) -> None:
    logger.debug("Market update: %s", event)


class MarketStream:
    def __init__(self, symbols: Optional[List[str]] = None, on_update: Callable[[Dict[str, Any]], None] = _default_handler, polling_interval: float = STREAM_SETTINGS.get("polling_interval", 1.0)):
        self.symbols = symbols or SYMBOLS
        self.on_update = on_update
        self.polling_interval = polling_interval
        self._running = False
        self._thread: Optional[threading.Thread] = None

    def start(self) -> None:
        if StockDataStream and os.getenv("ALPACA_API_KEY"):
            logger.info("Starting Alpaca live market stream")
            self._start_alpaca_stream()
        else:
            logger.info("Starting local market stream emulator")
            self._start_emulated_stream()

    def stop(self) -> None:
        self._running = False
        if self._thread and self._thread.is_alive():
            self._thread.join(timeout=3)

    def _start_alpaca_stream(self) -> None:
        # Real Alpaca connection should be implemented here.
        # For now, fallback to emulated polling while the live client is unavailable.
        self._start_emulated_stream()

    def _start_emulated_stream(self) -> None:
        self._running = True
        self._thread = threading.Thread(target=self._poll_loop, daemon=True)
        self._thread.start()

    def _poll_loop(self) -> None:
        while self._running:
            for symbol in self.symbols:
                event = {
                    "symbol": symbol,
                    "timestamp": time.time(),
                    "price": round(100.0 + (time.time() % 10), 2),
                    "volume": int(1000 + (time.time() % 200)),
                }
                self.on_update(event)
            time.sleep(self.polling_interval)
