from datetime import datetime, timedelta, timezone

from services.decision.engine import fuse_scores
from services.decision.providers.news_provider import is_news_fresh, news_score


def test_news_score_maps_known_impacts():
    assert news_score("low") == 20.0
    assert news_score("medium") == 50.0
    assert news_score("high") == 85.0
    assert news_score("unknown") == 0.0


def test_is_news_fresh_handles_naive_timestamp():
    result = is_news_fresh("2026-03-28T00:00:00")
    assert isinstance(result, bool)


def test_is_news_fresh_recent_and_stale_utc_timestamps():
    recent = (datetime.now(timezone.utc) - timedelta(minutes=5)).isoformat().replace(
        "+00:00", "Z"
    )
    stale = (datetime.now(timezone.utc) - timedelta(minutes=40)).isoformat().replace(
        "+00:00", "Z"
    )

    assert is_news_fresh(recent) is True
    assert is_news_fresh(stale) is False


def test_fuse_scores_clamps_and_uses_weighted_value():
    score = fuse_scores(crt=80.0, po3=60.0, volatility=40.0, news=20.0)
    assert 0 <= score <= 100
    assert score == 68.0
