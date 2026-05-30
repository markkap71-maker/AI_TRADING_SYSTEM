"""Research repository for archiving hypotheses, reviews, experiments, and outcomes."""
import json
import os
import uuid
from datetime import datetime
from typing import Any, Dict, List, Optional

from config import RESEARCH_STORAGE_PATH


class ResearchRepository:
    def __init__(self, path: Optional[str] = None):
        self.path = path or RESEARCH_STORAGE_PATH
        self._ensure_file()
        self.records = self._load_records()

    def _ensure_file(self) -> None:
        if not os.path.exists(self.path):
            with open(self.path, "w", encoding="utf-8") as file:
                json.dump([], file)

    def _load_records(self) -> List[Dict[str, Any]]:
        with open(self.path, "r", encoding="utf-8") as file:
            return json.load(file)

    def _save_records(self) -> None:
        with open(self.path, "w", encoding="utf-8") as file:
            json.dump(self.records, file, indent=2)

    def archive(self, record_type: str, content: Dict[str, Any], metadata: Optional[Dict[str, Any]] = None) -> str:
        record_id = f"{record_type}-{uuid.uuid4().hex[:8]}"
        entry = {
            "record_id": record_id,
            "type": record_type,
            "created_at": datetime.utcnow().isoformat(),
            "content": content,
            "metadata": metadata or {},
        }
        self.records.append(entry)
        self._save_records()
        return record_id

    def list(self, record_type: Optional[str] = None) -> List[Dict[str, Any]]:
        if record_type:
            return [record for record in self.records if record.get("type") == record_type]
        return list(self.records)

    def find(self, record_id: str) -> Optional[Dict[str, Any]]:
        for record in self.records:
            if record.get("record_id") == record_id:
                return record
        return None
