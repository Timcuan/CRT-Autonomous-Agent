from services.decision.openrouter_client import model_chain


def test_model_chain_pattern_reasoner():
    assert model_chain("pattern") == ["openai/gpt-5.4", "openai/gpt-5.4-mini"]
