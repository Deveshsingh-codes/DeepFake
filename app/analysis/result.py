from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from typing import Any


@dataclass
class AnalysisResult:
    analysis_id: str
    file_hash: str
    file_type: str
    analysis_type: str
    assessment: str
    risk_score: int | None
    risk_level: str
    model_status: str
    signals: list[str] = field(default_factory=list)
    evidence: dict[str, Any] = field(default_factory=dict)
    limitations: list[str] = field(default_factory=lambda: ["Forensic screening only - not legal or official verification."])
    timestamp: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)