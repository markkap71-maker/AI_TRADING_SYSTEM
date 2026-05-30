"""Strategy abstractions and simple built-in strategies."""
from __future__ import annotations
from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional


class Strategy(ABC):
    name: str
    version: str
    description: str
    parameters: Dict[str, Any]
    status: str

    def __init__(self, parameters: Optional[Dict[str, Any]] = None) -> None:
        self.parameters = parameters or {}

    @property
    def identifier(self) -> str:
        return f"{self.name}_v{self.version}"

    @abstractmethod
    def score_candidate(self, candidate: Dict[str, Any]) -> float:
        raise NotImplementedError

    def score_candidates(self, candidates: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        results: List[Dict[str, Any]] = []
        for candidate in candidates:
            score = self.score_candidate(candidate)
            results.append({**candidate, "score": score})
        return results


class OpeningMomentumStrategy(Strategy):
    name = "OpeningMomentum"
    version = "1.0"
    description = "Simple opening momentum rule-based strategy."
    status = "active"

    def score_candidate(self, candidate: Dict[str, Any]) -> float:
        price = float(candidate.get("price", 0.0))
        volume = int(candidate.get("volume", 0))
        return 1.0 if price > self.parameters.get("min_price", 5) and volume > self.parameters.get("min_volume", 500000) else 0.0


class StrategyFactory:
    @staticmethod
    def create_from_definition(definition: Dict[str, Any]) -> Strategy:
        name = definition.get("name")
        parameters = definition.get("parameters", {})
        if name == "OpeningMomentum":
            return OpeningMomentumStrategy(parameters=parameters)
        raise ValueError(f"Unknown strategy name: {name}")
