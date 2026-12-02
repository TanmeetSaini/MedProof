from services.search import combine_results

def test_keyword_results_come_first():
    keyword_rows = [("Tylenol", "warnings", "@@liver@@ damage")]
    meaning_rows = [("Lipitor", "warnings", "liver problems"), ("Tylenol", "warnings", "liver injury")]
    results = combine_results(keyword_rows, meaning_rows)
    assert len(results) == 2
    assert results[0]["brand_name"] == "Tylenol"
    assert results[0]["snippet"] == "@@liver@@ damage"
    assert results[1]["brand_name"] == "Lipitor"

def test_only_meaning_results():
    meaning_rows = [("Jardiance", "warnings", "heart failure")]
    results = combine_results([], meaning_rows)
    assert results[0]["brand_name"] == "Jardiance"
