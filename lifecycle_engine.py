"""Lifecycle engine for module diagnostics, readiness checks, and research state transitions."""
from datetime import datetime
from typing import Any, Dict, List, Optional


class LifecycleEngine:
    def __init__(self):
        self.stages: List[Dict[str, Any]] = []

    def record_stage(
        self,
        stage_name: str,
        status: str,
        details: Optional[str] = None,
        latency_seconds: Optional[float] = None,
        failures: int = 0,
        rejected_actions: int = 0,
        missing_data: int = 0,
        stage_event: str = "completed",
    ) -> None:
        self.stages.append({
            "stage_name": stage_name,
            "status": status,
            "event": stage_event,
            "details": details,
            "latency_seconds": latency_seconds,
            "failures": failures,
            "rejected_actions": rejected_actions,
            "missing_data": missing_data,
            "timestamp": datetime.utcnow().isoformat(),
        })

    def last_stage(self) -> Optional[Dict[str, Any]]:
        return self.stages[-1] if self.stages else None

    def summary(self) -> Dict[str, Any]:
        total = len(self.stages)
        failures = sum(stage.get("failures", 0) for stage in self.stages)
        rejected = sum(stage.get("rejected_actions", 0) for stage in self.stages)
        missing = sum(stage.get("missing_data", 0) for stage in self.stages)
        latencies = [stage.get("latency_seconds") for stage in self.stages if stage.get("latency_seconds") is not None]
        average_latency = sum(latencies) / len(latencies) if latencies else 0.0
        success_rate = 1.0 - (failures / total) if total else 0.0
        return {
            "stage_count": total,
            "success_rate": success_rate,
            "failures": failures,
            "rejected_actions": rejected,
            "missing_data": missing,
            "average_latency_seconds": average_latency,
            "current_stage": self.last_stage(),
            "history": list(self.stages),
        }

    def diagnostics_report(self) -> Dict[str, Any]:
        return {
            "generated_at": datetime.utcnow().isoformat(),
            "summary": self.summary(),
            "stages": list(self.stages),
        }
