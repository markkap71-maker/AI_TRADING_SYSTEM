"""Strategy registry loader and metadata utilities."""
import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional

from config import STRATEGY_REGISTRY_PATH


@dataclass(frozen=True)
class StrategyDefinition:
    name: str
    version: str
    description: str
    parameters: Dict[str, object]
    status: str
    strategy_id: Optional[str] = None
    change_log: List[Dict[str, object]] = field(default_factory=list)
    performance_history: List[Dict[str, object]] = field(default_factory=list)
    validation_results: Dict[str, object] = field(default_factory=dict)

    @property
    def identifier(self) -> str:
        return f"{self.name}_v{self.version}"

    @property
    def active(self) -> bool:
        return self.status.lower() == "active"


class StrategyRegistry:
    def __init__(self, path: Optional[str] = None):
        self.path = path or STRATEGY_REGISTRY_PATH
        self.definitions = self._load_definitions()

    def _load_definitions(self) -> List[StrategyDefinition]:
        path = Path(self.path)
        if not path.exists():
            return []
        with path.open("r", encoding="utf-8") as file:
            entries = json.load(file)
        return [StrategyDefinition(**entry) for entry in entries]

    def all_definitions(self) -> List[StrategyDefinition]:
        return list(self.definitions)

    def active_definitions(self) -> List[StrategyDefinition]:
        return [d for d in self.definitions if d.status == "active"]

    def find(self, name: str, version: Optional[str] = None) -> Optional[StrategyDefinition]:
        for d in self.definitions:
            if d.name == name and (version is None or d.version == version):
                return d
        return None

    def default_strategy(self) -> Optional[StrategyDefinition]:
        active = self.active_definitions()
        return active[0] if active else None

    def save(self) -> None:
        path = Path(self.path)
        with path.open("w", encoding="utf-8") as file:
            json.dump([self._serialize_definition(d) for d in self.definitions], file, indent=2)

    def register_change(self, name: str, version: str, change_entry: Dict[str, Any]) -> None:
        strategy = self.find(name, version)
        if not strategy:
            return
        strategy.change_log.append(change_entry)
        self.save()

    def record_performance(self, name: str, version: str, performance_entry: Dict[str, Any]) -> None:
        strategy = self.find(name, version)
        if not strategy:
            return
        strategy.performance_history.append(performance_entry)
        self.save()

    def record_validation_result(self, name: str, version: str, validation_name: str, result: Dict[str, Any]) -> None:
        strategy = self.find(name, version)
        if not strategy:
            return
        strategy.validation_results[validation_name] = result
        self.save()

    def _serialize_definition(self, definition: StrategyDefinition) -> Dict[str, Any]:
        return {
            "name": definition.name,
            "version": definition.version,
            "description": definition.description,
            "parameters": definition.parameters,
            "status": definition.status,
            "strategy_id": definition.strategy_id,
            "change_log": definition.change_log,
            "performance_history": definition.performance_history,
            "validation_results": definition.validation_results,
        }


if __name__ == "__main__":
    registry = StrategyRegistry()
    for definition in registry.all_definitions():
        print(definition)
