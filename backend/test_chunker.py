from services.chunker import chunk_text

def test_short_text_is_one_chunk():
    assert chunk_text("take one tablet daily") == ["take one tablet daily"]

def test_long_text_is_split():
    text = "word " * 450
    chunks = chunk_text(text, words_per_chunk=200)
    assert len(chunks) == 3
    assert len(chunks[2].split()) == 50

def test_empty_text_has_no_chunks():
    assert chunk_text("") == []