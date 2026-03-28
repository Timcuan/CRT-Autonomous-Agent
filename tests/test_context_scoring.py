from services.decision.providers.volatility_provider import volatility_score


def test_volatility_score_range():
    score = volatility_score(atr_ratio=1.2)
    assert 0 <= score <= 100
