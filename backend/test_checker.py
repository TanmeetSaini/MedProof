from providers.llm import FakeLLMProvider
from services.checker import NOT_ENOUGH, SUPPORTED, check_claim

GOOD_CHUNKS = [
    (1, "pregnancy", "There are limited data with semaglutide use in pregnant women.", 0.82),
]
WEAK_CHUNKS = [
    (1, "clinical_studies", "Patients were enrolled in a 30 week trial.", 0.62),
]
SUPPORTED_ANSWER = '{"verdict": "Supported by label", "chunk_id": 1, "quote": "limited data", "explanation": "x"}'

def test_weak_match_skips_llm():
    llm = FakeLLMProvider(answer=SUPPORTED_ANSWER)
    result = check_claim("Ozempic helps chess", WEAK_CHUNKS, llm)
    assert result["verdict"] == NOT_ENOUGH

def test_no_chunks():
    llm = FakeLLMProvider(answer=SUPPORTED_ANSWER)
    result = check_claim("any claim", [], llm)
    assert result["verdict"] == NOT_ENOUGH

def test_good_answer():
    llm = FakeLLMProvider(answer=SUPPORTED_ANSWER)
    result = check_claim("Ozempic in pregnancy", GOOD_CHUNKS, llm)
    assert result["verdict"] == SUPPORTED
    assert result["chunk_id"] == 1

def test_bad_json():
    llm = FakeLLMProvider(answer="this is not json")
    result = check_claim("Ozempic in pregnancy", GOOD_CHUNKS, llm)
    assert result["verdict"] == NOT_ENOUGH

def test_unknown_verdict():
    llm = FakeLLMProvider(answer='{"verdict": "Maybe"}')
    result = check_claim("Ozempic in pregnancy", GOOD_CHUNKS, llm)
    assert result["verdict"] == NOT_ENOUGH

def test_made_up_quote():
    answer = '{"verdict": "Supported by label", "chunk_id": 1, "quote": "safe for all pregnant women", "explanation": "x"}'
    llm = FakeLLMProvider(answer=answer)
    result = check_claim("Ozempic in pregnancy", GOOD_CHUNKS, llm)
    assert result["verdict"] == NOT_ENOUGH