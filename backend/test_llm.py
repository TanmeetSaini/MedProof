from providers.llm import FakeLLMProvider

def test_fake_llm_returns_set_answer():
    llm = FakeLLMProvider(answer="Supported by label")
    assert llm.ask("any prompt") == "Supported by label"