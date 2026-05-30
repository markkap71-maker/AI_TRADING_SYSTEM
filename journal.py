"""Trade journal for paper order executions."""
import csv
import json
import uuid
import os
from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, Optional, List, Any

from config import JOURNAL_CSV_PATH
from database import DatabaseManager

os.makedirs(os.path.dirname(JOURNAL_CSV_PATH), exist_ok=True)


@dataclass
class TradeRecord:
    trade_id: str
    timestamp: str
    symbol: str
    side: str
    qty: int
    position_size: Optional[float] = None
    entry_price: Optional[float] = None
    exit_price: Optional[float] = None
    stop_price: Optional[float] = None
    target_price: Optional[float] = None
    risk_multiple: Optional[float] = None
    risk_score: Optional[float] = None
    ai_score: Optional[float] = None
    critic_score: Optional[float] = None
    strategy: str = ""
    strategy_id: str = ""
    strategy_version: str = ""
    run_id: str = ""
    status: str = ""
    order_id: str = ""
    submitted_at: Optional[str] = None
    filled_at: Optional[str] = None
    entry_reason: str = ""
    exit_reason: str = ""
    market_regime: str = ""
    volume_profile: str = ""
    vwap_relationship: str = ""
    news: str = ""
    outcome: str = ""
    lessons: str = ""
    tags: List[str] = field(default_factory=list)
    screenshot_path: Optional[str] = None
    capital_efficiency: Optional[float] = None
    duration_seconds: Optional[float] = None
    market_context: Dict[str, Any] = field(default_factory=dict)
    notes: str = ""
    score: float = 0.0
    risk_result: str = ""
    order_result: str = ""
    critic_decision: Dict[str, Any] = field(default_factory=dict)
    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_csv_row(self) -> Dict[str, Any]:
        return {
            "trade_id": self.trade_id,
            "timestamp": self.timestamp,
            "symbol": self.symbol,
            "side": self.side,
            "qty": self.qty,
            "position_size": self.position_size,
            "entry_price": self.entry_price,
            "exit_price": self.exit_price,
            "stop_price": self.stop_price,
            "target_price": self.target_price,
            "risk_multiple": self.risk_multiple,
            "risk_score": self.risk_score,
            "ai_score": self.ai_score,
            "critic_score": self.critic_score,
            "strategy": self.strategy,
            "strategy_id": self.strategy_id,
            "strategy_version": self.strategy_version,
            "run_id": self.run_id,
            "status": self.status,
            "order_id": self.order_id,
            "submitted_at": self.submitted_at,
            "filled_at": self.filled_at,
            "entry_reason": self.entry_reason,
            "exit_reason": self.exit_reason,
            "market_regime": self.market_regime,
            "volume_profile": self.volume_profile,
            "vwap_relationship": self.vwap_relationship,
            "news": self.news,
            "outcome": self.outcome,
            "lessons": self.lessons,
            "tags": json.dumps(self.tags, ensure_ascii=False),
            "screenshot_path": self.screenshot_path,
            "capital_efficiency": self.capital_efficiency,
            "duration_seconds": self.duration_seconds,
            "market_context": json.dumps(self.market_context, ensure_ascii=False),
            "notes": self.notes,
            "score": self.score,
            "risk_result": self.risk_result,
            "order_result": self.order_result,
            "critic_decision": json.dumps(self.critic_decision, ensure_ascii=False),
            "metadata": json.dumps(self.metadata, ensure_ascii=False),
        }

    def to_db_record(self) -> Dict[str, Any]:
        return {
            "trade_id": self.trade_id,
            "timestamp": self.timestamp,
            "symbol": self.symbol,
            "side": self.side,
            "qty": self.qty,
            "position_size": self.position_size,
            "entry_price": self.entry_price,
            "exit_price": self.exit_price,
            "stop_price": self.stop_price,
            "target_price": self.target_price,
            "risk_multiple": self.risk_multiple,
            "risk_score": self.risk_score,
            "ai_score": self.ai_score,
            "critic_score": self.critic_score,
            "strategy": self.strategy,
            "strategy_id": self.strategy_id,
            "strategy_version": self.strategy_version,
            "run_id": self.run_id,
            "status": self.status,
            "order_id": self.order_id,
            "submitted_at": self.submitted_at,
            "filled_at": self.filled_at,
            "entry_reason": self.entry_reason,
            "exit_reason": self.exit_reason,
            "market_regime": self.market_regime,
            "volume_profile": self.volume_profile,
            "vwap_relationship": self.vwap_relationship,
            "news": self.news,
            "outcome": self.outcome,
            "lessons": self.lessons,
            "tags": json.dumps(self.tags, ensure_ascii=False),
            "capital_efficiency": self.capital_efficiency,
            "duration_seconds": self.duration_seconds,
            "market_context": json.dumps(self.market_context, ensure_ascii=False),
            "notes": self.notes,
            "score": self.score,
            "risk_result": self.risk_result,
            "order_result": self.order_result,
            "critic_decision": json.dumps(self.critic_decision, ensure_ascii=False),
            "metadata": json.dumps(self.metadata, ensure_ascii=False),
            "pnl": None,
        }


class TradeJournal:
    FIELDNAMES = [
        "trade_id",
        "timestamp",
        "symbol",
        "side",
        "qty",
        "position_size",
        "entry_price",
        "exit_price",
        "stop_price",
        "target_price",
        "risk_multiple",
        "risk_score",
        "ai_score",
        "critic_score",
        "strategy",
        "strategy_id",
        "strategy_version",
        "run_id",
        "status",
        "order_id",
        "submitted_at",
        "filled_at",
        "entry_reason",
        "exit_reason",
        "market_regime",
        "volume_profile",
        "vwap_relationship",
        "news",
        "outcome",
        "lessons",
        "tags",
        "screenshot_path",
        "capital_efficiency",
        "duration_seconds",
        "market_context",
        "notes",
        "score",
        "risk_result",
        "order_result",
        "critic_decision",
        "metadata",
    ]

    def __init__(self, path: str = JOURNAL_CSV_PATH, db: Optional[DatabaseManager] = None):
        self.path = path
        self._ensure_file()
        self.db = db or DatabaseManager()

    def _ensure_file(self) -> None:
        if not os.path.exists(self.path):
            with open(self.path, "w", newline="", encoding="utf-8") as file:
                writer = csv.DictWriter(file, fieldnames=self.FIELDNAMES)
                writer.writeheader()
            return

        with open(self.path, "r", newline="", encoding="utf-8") as file:
            reader = csv.DictReader(file)
            if reader.fieldnames == self.FIELDNAMES:
                return
            rows = [self._migrate_row(row) for row in reader]

        with open(self.path, "w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=self.FIELDNAMES)
            writer.writeheader()
            writer.writerows(rows)

    def _migrate_row(self, row: Dict[str, str]) -> Dict[str, str]:
        migrated = {
            "trade_id": row.get("trade_id") or str(uuid.uuid4()),
            "timestamp": row.get("timestamp", ""),
            "symbol": row.get("symbol", ""),
            "side": row.get("side", ""),
            "qty": row.get("qty", ""),
            "position_size": row.get("position_size", ""),
            "entry_price": row.get("entry_price", ""),
            "exit_price": row.get("exit_price", ""),
            "stop_price": row.get("stop_price", ""),
            "target_price": row.get("target_price", ""),
            "risk_multiple": row.get("risk_multiple", ""),
            "risk_score": row.get("risk_score", ""),
            "ai_score": row.get("ai_score", ""),
            "critic_score": row.get("critic_score", ""),
            "strategy": row.get("strategy", ""),
            "strategy_id": row.get("strategy_id", ""),
            "strategy_version": row.get("strategy_version", ""),
            "run_id": row.get("run_id", ""),
            "status": row.get("status", ""),
            "order_id": row.get("order_id", ""),
            "submitted_at": row.get("submitted_at", ""),
            "filled_at": row.get("filled_at", ""),
            "entry_reason": row.get("entry_reason", ""),
            "exit_reason": row.get("exit_reason", ""),
            "market_regime": row.get("market_regime", ""),
            "volume_profile": row.get("volume_profile", ""),
            "vwap_relationship": row.get("vwap_relationship", ""),
            "news": row.get("news", ""),
            "outcome": row.get("outcome", ""),
            "lessons": row.get("lessons", ""),
            "tags": row.get("tags", ""),
            "screenshot_path": row.get("screenshot_path", ""),
            "capital_efficiency": row.get("capital_efficiency", ""),
            "duration_seconds": row.get("duration_seconds", ""),
            "market_context": row.get("market_context", ""),
            "notes": row.get("notes", ""),
            "score": row.get("score", ""),
            "risk_result": row.get("risk_result", ""),
            "order_result": row.get("order_result", ""),
            "critic_decision": row.get("critic_decision", "{}"),
            "metadata": row.get("metadata", "{}"),
        }
        return migrated

    def _format_timestamp(self, value: Optional[object]) -> Optional[str]:
        if value is None:
            return None
        if hasattr(value, "isoformat"):
            return value.isoformat()
        return str(value)

    def log_trade(
        self,
        symbol: str,
        side: str,
        qty: int,
        status: str,
        order_id: str,
        trade_id: Optional[str] = None,
        submitted_at: Optional[object] = None,
        filled_at: Optional[object] = None,
        notes: str = "",
        strategy: str = "",
        score: float = 0.0,
        run_id: Optional[str] = None,
        risk_result: str = "",
        order_result: str = "",
        market_context: Optional[Dict] = None,
        strategy_version: str = "",
        strategy_id: str = "",
        entry_reason: str = "",
        exit_reason: str = "",
        stop_price: Optional[float] = None,
        target_price: Optional[float] = None,
        position_size: Optional[float] = None,
        risk_multiple: Optional[float] = None,
        risk_score: Optional[float] = None,
        ai_score: Optional[float] = None,
        critic_score: Optional[float] = None,
        market_regime: str = "",
        volume_profile: str = "",
        vwap_relationship: str = "",
        news: str = "",
        outcome: str = "",
        lessons: str = "",
        tags: Optional[List[str]] = None,
        screenshot_path: Optional[str] = None,
        critic_decision: Optional[Dict[str, Any]] = None,
        capital_efficiency: Optional[float] = None,
        duration_seconds: Optional[float] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> None:
        trade_id = trade_id or str(uuid.uuid4())
        run_id = run_id or f"run-{datetime.utcnow().strftime('%Y%m%dT%H%M%S')}-{uuid.uuid4().hex[:8]}"
        submitted_at_str = self._format_timestamp(submitted_at)
        filled_at_str = self._format_timestamp(filled_at)

        record = TradeRecord(
            trade_id=trade_id,
            timestamp=datetime.utcnow().isoformat(),
            symbol=symbol,
            side=side,
            qty=qty,
            position_size=position_size,
            entry_price=market_context.get("price") if market_context else None,
            exit_price=None,
            stop_price=stop_price,
            target_price=target_price,
            risk_multiple=risk_multiple,
            risk_score=risk_score,
            ai_score=ai_score,
            critic_score=critic_score,
            strategy=strategy,
            strategy_id=strategy_id or f"{strategy}_v{strategy_version}",
            strategy_version=strategy_version,
            run_id=run_id,
            status=status,
            order_id=order_id,
            submitted_at=submitted_at_str,
            filled_at=filled_at_str,
            entry_reason=entry_reason,
            exit_reason=exit_reason,
            market_regime=market_regime,
            volume_profile=volume_profile,
            vwap_relationship=vwap_relationship,
            news=news,
            outcome=outcome,
            lessons=lessons,
            tags=tags or [],
            screenshot_path=screenshot_path,
            critic_decision=critic_decision or {},
            capital_efficiency=capital_efficiency,
            duration_seconds=duration_seconds,
            market_context=market_context or {},
            notes=notes,
            score=score,
            risk_result=risk_result,
            order_result=order_result,
            metadata=metadata or {},
        )

        with open(self.path, "a", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=self.FIELDNAMES)
            writer.writerow(record.to_csv_row())

        self.db.insert_trade(record.to_db_record())

        print(f"[journal] Logged trade: {record}")
        return trade_id

    def get_trade(self, trade_id: str) -> Optional[Dict[str, Any]]:
        rows = self.db.query("trades", filters={"trade_id": trade_id})
        return rows[0] if rows else None

    def query_trades(self, filters: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        return self.db.query("trades", filters=filters)

    def update_trade(self, trade_id: str, updates: Dict[str, Any]) -> int:
        if not trade_id or not updates:
            return 0
        sanitized: Dict[str, Any] = {}
        for key, value in updates.items():
            if key in {"market_context", "metadata", "critic_decision", "tags"}:
                sanitized[key] = json.dumps(value, ensure_ascii=False)
            else:
                sanitized[key] = value

        updated = self.db.update_trade(trade_id, sanitized)
        if updated:
            self._rewrite_csv_with_trade_update(trade_id, sanitized)
        return updated

    def _rewrite_csv_with_trade_update(self, trade_id: str, updates: Dict[str, Any]) -> None:
        with open(self.path, "r", newline="", encoding="utf-8") as file:
            reader = csv.DictReader(file)
            rows = [row for row in reader]

        updated_rows: List[Dict[str, Any]] = []
        for row in rows:
            if row.get("trade_id") == trade_id:
                row.update({
                    key: json.dumps(value, ensure_ascii=False) if isinstance(value, (dict, list)) else value
                    for key, value in updates.items()
                })
            updated_rows.append(row)

        with open(self.path, "w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=self.FIELDNAMES)
            writer.writeheader()
            writer.writerows(updated_rows)

    def log_entry(
        self,
        symbol: str,
        side: str,
        qty: int,
        strategy: str,
        strategy_version: str,
        order_id: str = "",
        score: float = 0.0,
        position_size: Optional[float] = None,
        risk_multiple: Optional[float] = None,
        entry_reason: str = "signal",
        market_context: Optional[Dict[str, Any]] = None,
        tags: Optional[List[str]] = None,
        screenshot_path: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> str:
        trade_id = str(uuid.uuid4())
        self.log_trade(
            symbol=symbol,
            side=side,
            qty=qty,
            status="pending",
            order_id=order_id,
            trade_id=trade_id,
            submitted_at=None,
            filled_at=None,
            notes="entry logged",
            strategy=strategy,
            strategy_version=strategy_version,
            strategy_id=f"{strategy}_v{strategy_version}",
            score=score,
            run_id=None,
            risk_result="pending",
            order_result="pending",
            market_context=market_context,
            entry_reason=entry_reason,
            position_size=position_size,
            risk_multiple=risk_multiple,
            tags=tags,
            screenshot_path=screenshot_path,
            metadata=metadata,
        )
        return trade_id

    def finalize_trade(
        self,
        trade_id: str,
        status: str,
        exit_price: Optional[float] = None,
        filled_at: Optional[object] = None,
        exit_reason: str = "completion",
        outcome: str = "executed",
        lessons: str = "",
        critic_decision: Optional[Dict[str, Any]] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> int:
        updates: Dict[str, Any] = {
            "status": status,
            "exit_price": exit_price,
            "filled_at": self._format_timestamp(filled_at),
            "exit_reason": exit_reason,
            "outcome": outcome,
            "lessons": lessons,
            "critic_decision": critic_decision or {},
            "metadata": metadata or {},
        }
        return self.update_trade(trade_id, updates)

    def close(self) -> None:
        self.db.close()


Journal = TradeJournal
