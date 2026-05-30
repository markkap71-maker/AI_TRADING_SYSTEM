"""Database layer for trade, signal and market storage."""
import os
import sqlite3
from typing import List, Dict, Any, Optional

from config import DB_PATH

os.makedirs(os.path.dirname(DB_PATH) or ".", exist_ok=True)


class DatabaseManager:
    def __init__(self, path: str = DB_PATH):
        self.path = path
        self.connection = sqlite3.connect(self.path, check_same_thread=False)
        self.connection.row_factory = sqlite3.Row
        self._initialize_schema()

    def _initialize_schema(self) -> None:
        with self.connection:
            self.connection.execute(
                """
                CREATE TABLE IF NOT EXISTS trades (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    trade_id TEXT,
                    timestamp TEXT,
                    symbol TEXT,
                    side TEXT,
                    qty REAL,
                    position_size REAL,
                    entry_price REAL,
                    exit_price REAL,
                    stop_price REAL,
                    target_price REAL,
                    risk_multiple REAL,
                    risk_score REAL,
                    ai_score REAL,
                    critic_score REAL,
                    strategy TEXT,
                    strategy_id TEXT,
                    strategy_version TEXT,
                    run_id TEXT,
                    status TEXT,
                    order_id TEXT,
                    submitted_at TEXT,
                    filled_at TEXT,
                    entry_reason TEXT,
                    exit_reason TEXT,
                    market_regime TEXT,
                    volume_profile TEXT,
                    vwap_relationship TEXT,
                    news TEXT,
                    outcome TEXT,
                    lessons TEXT,
                    tags TEXT,
                    screenshot_path TEXT,
                    capital_efficiency REAL,
                    duration_seconds REAL,
                    market_context TEXT,
                    notes TEXT,
                    score REAL,
                    risk_result TEXT,
                    order_result TEXT,
                    critic_decision TEXT,
                    pnl REAL,
                    metadata TEXT
                )
                """
            )
            self._ensure_columns("trades", {
                "trade_id": "TEXT",
                "position_size": "REAL",
                "stop_price": "REAL",
                "target_price": "REAL",
                "risk_multiple": "REAL",
                "risk_score": "REAL",
                "ai_score": "REAL",
                "critic_score": "REAL",
                "strategy_id": "TEXT",
                "entry_reason": "TEXT",
                "exit_reason": "TEXT",
                "market_regime": "TEXT",
                "volume_profile": "TEXT",
                "vwap_relationship": "TEXT",
                "news": "TEXT",
                "outcome": "TEXT",
                "lessons": "TEXT",
                "tags": "TEXT",
                "screenshot_path": "TEXT",
                "capital_efficiency": "REAL",
                "duration_seconds": "REAL",
                "risk_result": "TEXT",
                "order_result": "TEXT",
                "critic_decision": "TEXT",
            })
            self.connection.execute(
                """
                CREATE TABLE IF NOT EXISTS signals (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp TEXT,
                    symbol TEXT,
                    signal_type TEXT,
                    score REAL,
                    metadata TEXT
                )
                """
            )
            self.connection.execute(
                """
                CREATE TABLE IF NOT EXISTS market_data (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp TEXT,
                    symbol TEXT,
                    price REAL,
                    volume REAL,
                    metadata TEXT
                )
                """
            )

    def _ensure_columns(self, table: str, columns: Dict[str, str]) -> None:
        cursor = self.connection.execute(f"PRAGMA table_info({table})")
        existing = {row[1] for row in cursor.fetchall()}
        for name, col_type in columns.items():
            if name not in existing:
                self.connection.execute(f"ALTER TABLE {table} ADD COLUMN {name} {col_type}")

    def insert(self, table: str, record: Dict[str, Any]) -> int:
        keys = ", ".join(record.keys())
        placeholders = ", ".join(["?" for _ in record])
        sql = f"INSERT INTO {table} ({keys}) VALUES ({placeholders})"
        values = tuple(record.values())
        with self.connection:
            cursor = self.connection.execute(sql, values)
            return cursor.lastrowid

    def insert_trade(self, trade_record: Dict[str, Any]) -> int:
        return self.insert("trades", trade_record)

    def update_trade(self, trade_id: str, updates: Dict[str, Any]) -> int:
        if not updates:
            return 0
        columns = [f"{key} = ?" for key in updates.keys()]
        sql = f"UPDATE trades SET {', '.join(columns)} WHERE trade_id = ?"
        values = tuple(updates.values()) + (trade_id,)
        with self.connection:
            cursor = self.connection.execute(sql, values)
            return cursor.rowcount

    def query(self, table: str, filters: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        sql = f"SELECT * FROM {table}"
        params: List[Any] = []
        if filters:
            conditions = [f"{key} = ?" for key in filters.keys()]
            sql += " WHERE " + " AND ".join(conditions)
            params = list(filters.values())
        cursor = self.connection.execute(sql, params)
        columns = [col[0] for col in cursor.description]
        return [dict(zip(columns, row)) for row in cursor.fetchall()]

    def close(self) -> None:
        self.connection.close()
