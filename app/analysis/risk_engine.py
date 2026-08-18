from __future__ import annotations

from collections.abc import Iterable


def risk_level(score: int | None) -> str:
    if score is None:
        return "INCONCLUSIVE"
    return "LOW" if score < 25 else "MODERATE" if score < 50 else "HIGH" if score < 75 else "VERY HIGH"


def assess(signals: Iterable[tuple[str, float | None]], minimum_evidence: int = 1) -> tuple[int | None, str, list[str]]:
    usable = [(name, max(0.0, min(1.0, value))) for name, value in signals if value is not None]
    if len(usable) < minimum_evidence:
        return None, "INCONCLUSIVE", []
    score = round(sum(value for _, value in usable) / len(usable) * 100)
    return score, risk_level(score), [name for name, value in usable if value >= 0.4]