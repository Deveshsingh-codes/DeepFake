from app.analysis.risk_engine import assess, risk_level


def test_risk_thresholds():
    assert risk_level(24) == "LOW"
    assert risk_level(50) == "HIGH"
    assert assess([("signal", 0.8)])[0] == 80
    assert assess([])[0] is None