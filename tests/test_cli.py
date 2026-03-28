from services.control.cli import format_status


def test_format_status_contains_latency_and_queue():
    out = format_status(queue_depth=3, latency_ms=1200)
    assert "queue=3" in out
    assert "latency_ms=1200" in out
