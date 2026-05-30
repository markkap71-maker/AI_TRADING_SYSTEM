"""Experiment tracking lab for research proposals and evidence-driven validation."""
import json
import os
import uuid
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Dict, List, Optional

from config import EXPERIMENTS_PATH


@dataclass
class ExperimentRecord:
    experiment_id: str
    title: str
    reason: str
    expected_benefit: str
    created_at: str
    strategy: str = ""
    strategy_version: str = ""
    parameter_changed: str = ""
    date: str = ""
    status: str = "proposed"
    replay_result: Dict[str, Any] = field(default_factory=dict)
    critic_result: Dict[str, Any] = field(default_factory=dict)
    hermes_result: Dict[str, Any] = field(default_factory=dict)
    metadata: Dict[str, Any] = field(default_factory=dict)


class ExperimentLab:
    def __init__(self, path: Optional[str] = None):
        self.path = path or EXPERIMENTS_PATH
        self._ensure_file()
        self.experiments = self._load_experiments()

    def _ensure_file(self) -> None:
        if not os.path.exists(self.path):
            with open(self.path, "w", encoding="utf-8") as file:
                json.dump([], file)

    def _load_experiments(self) -> List[Dict[str, Any]]:
        with open(self.path, "r", encoding="utf-8") as file:
            return json.load(file)

    def _save_experiments(self) -> None:
        with open(self.path, "w", encoding="utf-8") as file:
            json.dump(self.experiments, file, indent=2)

    def propose_experiment(
        self,
        title: str,
        reason: str,
        expected_benefit: str,
        strategy: str,
        strategy_version: str,
        parameter_changed: str = "",
        metadata: Optional[Dict[str, Any]] = None,
    ) -> str:
        experiment_id = str(uuid.uuid4())
        record = ExperimentRecord(
            experiment_id=experiment_id,
            title=title,
            reason=reason,
            expected_benefit=expected_benefit,
            created_at=datetime.utcnow().isoformat(),
            date=datetime.utcnow().date().isoformat(),
            strategy=strategy,
            strategy_version=strategy_version,
            parameter_changed=parameter_changed,
            metadata=metadata or {},
        )
        self.experiments.append(record.__dict__)
        self._save_experiments()
        return experiment_id

    def update_experiment(self, experiment_id: str, updates: Dict[str, Any]) -> bool:
        for record in self.experiments:
            if record.get("experiment_id") == experiment_id:
                record.update(updates)
                record["updated_at"] = datetime.utcnow().isoformat()
                self._save_experiments()
                return True
        return False

    def record_replay_result(self, experiment_id: str, replay_result: Dict[str, Any]) -> bool:
        return self.update_experiment(experiment_id, {"replay_result": replay_result})

    def record_critic_result(self, experiment_id: str, critic_result: Dict[str, Any]) -> bool:
        return self.update_experiment(experiment_id, {"critic_result": critic_result})

    def record_hermes_result(self, experiment_id: str, hermes_result: Dict[str, Any]) -> bool:
        return self.update_experiment(experiment_id, {"hermes_result": hermes_result})

    def set_status(self, experiment_id: str, status: str) -> bool:
        return self.update_experiment(experiment_id, {"status": status})

    def get_experiment(self, experiment_id: str) -> Optional[Dict[str, Any]]:
        for record in self.experiments:
            if record.get("experiment_id") == experiment_id:
                return record
        return None

    def list_experiments(self, status: Optional[str] = None) -> List[Dict[str, Any]]:
        if status:
            return [exp for exp in self.experiments if exp.get("status") == status]
        return list(self.experiments)
