from services.storage.db import insert_signal


def test_insert_signal_returns_true(tmp_path):
    db_path = tmp_path / "crt.db"
    ok = insert_signal(str(db_path), "evt-1", '{"x":1}')
    assert ok is True
