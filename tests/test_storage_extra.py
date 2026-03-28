from services.storage.db import insert_signal


def test_insert_signal_rejects_duplicate_event_id(tmp_path):
    db_path = tmp_path / "nested" / "crt.db"

    first = insert_signal(str(db_path), "evt-1", '{"x":1}')
    second = insert_signal(str(db_path), "evt-1", '{"x":2}')

    assert first is True
    assert second is False
