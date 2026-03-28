import pytest

from services.api import idempotency


@pytest.fixture(autouse=True)
def clear_idempotency_state():
    idempotency._seen.clear()
    yield
    idempotency._seen.clear()
