from __future__ import annotations

import json
import sqlite3
from pathlib import Path

from app.analysis.result import AnalysisResult


class Database:
    def __init__(self, path: str | Path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.initialize()

    def initialize(self) -> None:
        with sqlite3.connect(self.path) as connection:
            connection.execute("CREATE TABLE IF NOT EXISTS analyses (analysis_id TEXT PRIMARY KEY, timestamp TEXT, file_hash TEXT, file_type TEXT, analysis_type TEXT, result TEXT, risk_score INTEGER, model_status TEXT, summary TEXT)")

    def save(self, result: AnalysisResult) -> None:
        summary = json.dumps({"signals": result.signals, "evidence": result.evidence, "limitations": result.limitations}, default=str)
        with sqlite3.connect(self.path) as connection:
            connection.execute("INSERT OR REPLACE INTO analyses VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)", (result.analysis_id, result.timestamp, result.file_hash, result.file_type, result.analysis_type, result.assessment, result.risk_score, result.model_status, summary))

    def list(self, query: str = "") -> list[tuple]:
        with sqlite3.connect(self.path) as connection:
            return connection.execute("SELECT analysis_id, timestamp, file_hash, file_type, analysis_type, result, risk_score, model_status, summary FROM analyses WHERE file_hash LIKE ? OR file_type LIKE ? OR result LIKE ? ORDER BY timestamp DESC", (f"%{query}%", f"%{query}%", f"%{query}%")).fetchall()

    def delete(self, analysis_id: str) -> None:
        with sqlite3.connect(self.path) as connection:
            connection.execute("DELETE FROM analyses WHERE analysis_id = ?", (analysis_id,))

    def clear(self) -> None:
        with sqlite3.connect(self.path) as connection:
            connection.execute("DELETE FROM analyses")