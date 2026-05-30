"""Automated reporting archive for daily, weekly, and research reports."""
import json
import os
from datetime import datetime
from typing import Any, Dict, List, Optional

from config import REPORT_ARCHIVE_PATH


class ReportArchive:
    def __init__(self, path: Optional[str] = None):
        self.path = path or REPORT_ARCHIVE_PATH
        self._ensure_file()
        self.reports = self._load_reports()

    def _ensure_file(self) -> None:
        if not os.path.exists(self.path):
            with open(self.path, "w", encoding="utf-8") as file:
                json.dump([], file)

    def _load_reports(self) -> List[Dict[str, Any]]:
        with open(self.path, "r", encoding="utf-8") as file:
            return json.load(file)

    def _save_reports(self) -> None:
        with open(self.path, "w", encoding="utf-8") as file:
            json.dump(self.reports, file, indent=2)

    def archive_report(self, report_type: str, content: Dict[str, Any], metadata: Optional[Dict[str, Any]] = None) -> str:
        report_id = f"report-{datetime.utcnow().strftime('%Y%m%dT%H%M%S')}-{len(self.reports)+1}"
        record = {
            "report_id": report_id,
            "created_at": datetime.utcnow().isoformat(),
            "report_type": report_type,
            "content": content,
            "metadata": metadata or {},
        }
        self.reports.append(record)
        self._save_reports()
        return report_id

    def list_reports(self, report_type: Optional[str] = None) -> List[Dict[str, Any]]:
        if report_type:
            return [report for report in self.reports if report.get("report_type") == report_type]
        return list(self.reports)
