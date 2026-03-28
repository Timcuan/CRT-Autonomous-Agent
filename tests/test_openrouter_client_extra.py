import httpx

from services.decision.openrouter_client import call_json, model_chain


def test_model_chain_context():
    assert model_chain("context") == ["openai/gpt-5.4-mini", "openai/gpt-5.4-nano"]


def test_model_chain_default_branch():
    assert model_chain("anything-else") == ["openai/gpt-5.3-chat", "openai/gpt-5.4-mini"]


def test_call_json_success_on_first_model(monkeypatch):
    monkeypatch.setenv("OPENROUTER_API_KEY", "test-key")
    seen_models = []

    class FakeResponse:
        def raise_for_status(self):
            return None

        def json(self):
            return {"ok": True}

    class FakeClient:
        def __init__(self, timeout):
            self.timeout = timeout

        def __enter__(self):
            return self

        def __exit__(self, exc_type, exc, tb):
            return False

        def post(self, url, json, headers):
            seen_models.append(json["model"])
            return FakeResponse()

    monkeypatch.setattr("services.decision.openrouter_client.httpx.Client", FakeClient)

    result = call_json("pattern", [{"role": "user", "content": "hi"}], {"type": "object"})

    assert result == {"model": "openai/gpt-5.4", "raw": {"ok": True}}
    assert seen_models == ["openai/gpt-5.4"]


def test_call_json_fallback_to_second_model_when_first_raises_http_error(monkeypatch):
    monkeypatch.setenv("OPENROUTER_API_KEY", "test-key")
    seen_models = []

    class FakeResponse:
        def __init__(self, should_fail):
            self.should_fail = should_fail

        def raise_for_status(self):
            if self.should_fail:
                raise httpx.HTTPError("boom")

        def json(self):
            return {"ok": True}

    class FakeClient:
        def __init__(self, timeout):
            self.timeout = timeout

        def __enter__(self):
            return self

        def __exit__(self, exc_type, exc, tb):
            return False

        def post(self, url, json, headers):
            seen_models.append(json["model"])
            return FakeResponse(should_fail=len(seen_models) == 1)

    monkeypatch.setattr("services.decision.openrouter_client.httpx.Client", FakeClient)

    result = call_json("pattern", [{"role": "user", "content": "hi"}], {"type": "object"})

    assert result == {"model": "openai/gpt-5.4-mini", "raw": {"ok": True}}
    assert seen_models == ["openai/gpt-5.4", "openai/gpt-5.4-mini"]


def test_call_json_raises_runtime_error_when_all_attempts_fail(monkeypatch):
    monkeypatch.setenv("OPENROUTER_API_KEY", "test-key")

    class FakeResponse:
        def raise_for_status(self):
            raise httpx.HTTPError("boom")

    class FakeClient:
        def __init__(self, timeout):
            self.timeout = timeout

        def __enter__(self):
            return self

        def __exit__(self, exc_type, exc, tb):
            return False

        def post(self, url, json, headers):
            return FakeResponse()

    monkeypatch.setattr("services.decision.openrouter_client.httpx.Client", FakeClient)

    try:
        call_json("pattern", [{"role": "user", "content": "hi"}], {"type": "object"})
    except RuntimeError as exc:
        assert str(exc) == "all_models_failed"
    else:
        raise AssertionError("RuntimeError not raised")
