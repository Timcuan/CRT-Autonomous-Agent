from datetime import datetime, timezone


def is_news_fresh(published_at_iso: str, max_age_minutes: int = 30) -> bool:
    published = datetime.fromisoformat(published_at_iso.replace("Z", "+00:00"))
    if published.tzinfo is None:
        published = published.replace(tzinfo=timezone.utc)
    age = datetime.now(timezone.utc) - published
    return age.total_seconds() <= max_age_minutes * 60


def news_score(impact: str) -> float:
    table = {"low": 20.0, "medium": 50.0, "high": 85.0}
    return table.get(impact.lower(), 0.0)
