from pathlib import Path


def test_systemd_units_exist():
    assert Path("deploy/systemd/crt-api.service").exists()
    assert Path("deploy/systemd/crt-worker.service").exists()
    assert Path("deploy/systemd/crt-telegram.service").exists()
