def chunk_text(text, words_per_chunk=200):
    words = text.split()
    chunks = []
    current_words = []

    for word in words:
        current_words.append(word)
        if len(current_words) == words_per_chunk:
            chunks.append(" ".join(current_words))
            current_words = []

    # leftover words at the end
    if len(current_words) > 0:
        chunks.append(" ".join(current_words))

    return chunks