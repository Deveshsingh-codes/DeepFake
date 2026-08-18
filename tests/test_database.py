from app.analysis.result import AnalysisResult
from app.database.database import Database


def test_database_round_trip(tmp_path):
    database = Database(tmp_path / "test.sqlite3")
    result = AnalysisResult("id", "hash", "image", "image", "INCONCLUSIVE", None, "INCONCLUSIVE", "unavailable")
    database.save(result)
    assert database.list()[0][0] == "id"
    database.delete("id")
    assert database.list() == []