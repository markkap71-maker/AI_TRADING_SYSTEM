from typing import Dict, List, Any


def score_candidates(candidates: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    scored: List[Dict[str, Any]] = []
    print("[scoring] Scoring candidates")

    for candidate in candidates:
        price = float(candidate.get("price", 0.0))
        volume = int(candidate.get("volume", 0))
        score = 1 if price > 5 and volume > 500000 else 0
        result = {
            "symbol": candidate["symbol"],
            "price": price,
            "volume": volume,
            "score": score,
        }
        print(f"[scoring] {result}")
        scored.append(result)

    return scored


class AIScorer:
    """Compatibility stub for legacy analytics/orchestrator imports."""

    def score(self, signal: Dict[str, Any]) -> float:
        scored = score_candidates([signal])
        return scored[0].get("score", 0.0)
