#!/usr/bin/env python3
"""Startup validation helper for the AI Trading System.

This script verifies that the critical project components can be imported and
initialized cleanly, including environment variables, Alpaca connectivity,
SQLite database access, strategy registration, journal availability,
analytics, and the risk engine.
"""

import os
import sys
from dataclasses import dataclass
from typing import List, Optional

from dotenv import load_dotenv

load_dotenv()


@dataclass
class CheckResult:
    name: str
    ok: bool
    message: str


def record(results: List[CheckResult], name: str, ok: bool, message: str = "") -> None:
    results.append(CheckResult(name=name, ok=ok, message=message))


def check_environment(results: List[CheckResult]) -> Optional[dict]:
    missing = [key for key in ["ALPACA_API_KEY", "ALPACA_SECRET_KEY"] if not os.getenv(key)]
    if missing:
        record(results, "Environment variables", True, f"Paper-only startup: missing Alpaca credentials ({', '.join(missing)})")
        return None
    record(results, "Environment variables", True, "Required Alpaca environment variables are present.")
    return {"ALPACA_API_KEY": os.getenv("ALPACA_API_KEY"), "ALPACA_SECRET_KEY": os.getenv("ALPACA_SECRET_KEY")}


def check_config_import(results: List[CheckResult]) -> Optional[object]:
    try:
        import config  # noqa: F401
    except Exception as exc:
        record(results, "Config import", False, f"Failed to import config: {exc}")
        return None
    record(results, "Config import", True, "Config module imported successfully.")
    return config


def check_alpaca_connection(results: List[CheckResult], credentials: Optional[dict]) -> None:
    if credentials is None:
        record(results, "Alpaca connection", False, "Skipped because environment variables are missing.")
        return

    try:
        from alpaca.trading.client import TradingClient
        from alpaca.data.historical import StockHistoricalDataClient
        from alpaca.data.requests import StockSnapshotRequest
    except Exception as exc:
        record(results, "Alpaca imports", False, f"Failed to import Alpaca SDK: {exc}")
        return

    try:
        trading_client = TradingClient(credentials["ALPACA_API_KEY"], credentials["ALPACA_SECRET_KEY"], paper=True)
        account = trading_client.get_account()
        record(results, "Alpaca account", True, f"Connected to Alpaca account: {getattr(account, 'id', 'unknown')}")
    except Exception as exc:
        record(results, "Alpaca account", False, f"Failed Alpaca trading client connection: {exc}")
        return

    try:
        historical_client = StockHistoricalDataClient(credentials["ALPACA_API_KEY"], credentials["ALPACA_SECRET_KEY"])
        request = StockSnapshotRequest(symbol_or_symbols=["AAPL"])
        snapshots = historical_client.get_stock_snapshot(request)
        if snapshots:
            record(results, "Alpaca market data", True, "Successfully retrieved a stock snapshot from Alpaca.")
        else:
            record(results, "Alpaca market data", False, "Alpaca snapshot query returned no data.")
    except Exception as exc:
        record(results, "Alpaca market data", False, f"Failed Alpaca data request: {exc}")


def check_database_connection(results: List[CheckResult]) -> None:
    try:
        from database import DatabaseManager
        db = DatabaseManager()
        rows = db.query("trades")
        db.close()
        record(results, "Database connection", True, f"Connected to SQLite and found {len(rows)} trades.")
    except Exception as exc:
        record(results, "Database connection", False, f"Failed to open database or query trades: {exc}")


def check_strategy_registration(results: List[CheckResult]) -> None:
    try:
        from strategy_registry import StrategyRegistry
        registry = StrategyRegistry()
        definitions = registry.all_definitions()
        active = registry.active_definitions()
        if not definitions:
            record(results, "Strategy registry", False, "No strategy definitions found in registry.")
            return
        if not active:
            record(results, "Strategy registry", False, "No active strategies found.")
            return
        record(results, "Strategy registry", True, f"Loaded {len(definitions)} strategies, {len(active)} active.")
    except Exception as exc:
        record(results, "Strategy registry", False, f"Failed to initialize strategy registry: {exc}")


def check_journal_availability(results: List[CheckResult]) -> None:
    try:
        from journal import TradeJournal
        journal = TradeJournal()
        exists = os.path.exists(journal.path)
        journal.close()
        if exists:
            record(results, "Journal availability", True, f"Journal file exists at {journal.path}")
        else:
            record(results, "Journal availability", False, f"Journal file missing after initialization: {journal.path}")
    except Exception as exc:
        record(results, "Journal availability", False, f"Failed to initialize TradeJournal: {exc}")


def check_analytics_availability(results: List[CheckResult]) -> None:
    try:
        from analytics import Analytics
        analytics = Analytics()
        summary = analytics.symbol_stats()
        record(results, "Analytics availability", True, f"Analytics initialized; symbol_stats returned {len(summary)} entries.")
    except Exception as exc:
        record(results, "Analytics availability", False, f"Failed to initialize Analytics: {exc}")


def check_risk_engine_availability(results: List[CheckResult]) -> None:
    try:
        from risk_tracker import RiskTracker
        tracker = RiskTracker()
        duplicates = tracker.find_duplicate_orders()
        record(results, "Risk engine availability", True, f"RiskTracker initialized; found {len(duplicates)} duplicate groups.")
    except Exception as exc:
        record(results, "Risk engine availability", False, f"Failed to initialize RiskTracker: {exc}")


def check_main_import(results: List[CheckResult]) -> None:
    try:
        import main  # noqa: F401
        record(results, "Main import", True, "Main module imported successfully.")
    except Exception as exc:
        record(results, "Main import", False, f"Failed to import main: {exc}")


def run_checks() -> List[CheckResult]:
    results: List[CheckResult] = []
    credentials = check_environment(results)
    check_config_import(results)
    check_alpaca_connection(results, credentials)
    check_database_connection(results)
    check_strategy_registration(results)
    check_journal_availability(results)
    check_analytics_availability(results)
    check_risk_engine_availability(results)
    check_main_import(results)
    return results


def summarize(results: List[CheckResult]) -> str:
    ok = [r for r in results if r.ok]
    failed = [r for r in results if not r.ok]
    if len(failed) == 0:
        return "WORKING"
    if len(ok) > 0:
        return "PARTIALLY WORKING"
    return "BROKEN"


def main() -> int:
    results = run_checks()
    print("\nSTARTUP CHECK RESULTS")
    print("=====================")
    for result in results:
        status = "OK" if result.ok else "FAIL"
        print(f"{status:4} | {result.name:25} | {result.message}")

    status = summarize(results)
    print("\nSUMMARY:", status)
    print("=====================")

    return 0 if status == "WORKING" else 1


if __name__ == "__main__":
    raise SystemExit(main())
