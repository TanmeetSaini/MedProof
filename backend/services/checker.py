import json

MIN_SIMILARITY = 0.65
SUPPORTED = "Supported by label"
CONTRADICTED = "Contradicted by label"
NOT_ENOUGH = "Not enough label evidence"
VERDICTS = [SUPPORTED, CONTRADICTED, NOT_ENOUGH]

def not_enough_result(explanation):
    return {
        "verdict": NOT_ENOUGH,
        "chunk_id": None,
        "quote": None,
        "explanation": explanation,
    }

def build_prompt(claim, chunks):
    prompt = "You check claims about a drug using only its FDA label.\n\n"
    prompt = prompt + "Claim: " + claim + "\n\n"
    prompt = prompt + "Label text:\n"
    for chunk in chunks:
        chunk_id = chunk[0]
        section_name = chunk[1]
        chunk_text = chunk[2]
        prompt = prompt + "[chunk " + str(chunk_id) + ", " + section_name + "]\n"
        prompt = prompt + chunk_text + "\n\n"

    prompt = prompt + "Pick one verdict:\n"
    prompt = prompt + "- " + SUPPORTED + ": the label text says the claim is true\n"
    prompt = prompt + "- " + CONTRADICTED + ": the label text says the claim is false\n"
    prompt = prompt + "- " + NOT_ENOUGH + ": the label text does not clearly settle it\n\n"
    prompt = prompt + "Copy one short quote word for word from one chunk.\n"
    prompt = prompt + "Do not skip words, do not join sentences with '...', and do not change any characters.\n"
    prompt = prompt + "Reply with only JSON in this format:\n"
    prompt = prompt + '{"verdict": "...", "chunk_id": 123, "quote": "...", "explanation": "..."}'
    return prompt

def clean_text(text):
    text = text.replace("\u2010", "-")
    text = text.replace("\u2011", "-")
    text = text.replace("\u2013", "-")
    words = text.split()
    return " ".join(words)

def check_claim(claim, chunks, llm):
    if len(chunks) == 0:
        return not_enough_result("No label text found for this drug.")

    best_similarity = chunks[0][3]
    if best_similarity < MIN_SIMILARITY:
        return not_enough_result("The label does not talk about this claim.")

    prompt = build_prompt(claim, chunks)
    answer = llm.ask(prompt)
    try:
        result = json.loads(answer)
    except json.JSONDecodeError:
        return not_enough_result("Could not read the model's answer.")

    verdict = result.get("verdict")
    if verdict not in VERDICTS:
        return not_enough_result("The model gave an unknown verdict.")
    
    if verdict == NOT_ENOUGH:
        return not_enough_result(result.get("explanation", ""))

    cited_text = None
    for chunk in chunks:
        if chunk[0] == result.get("chunk_id"):
            cited_text = chunk[2]

    if cited_text is None:
        return not_enough_result("The model cited a chunk it was not given.")

    quote = result.get("quote")
    if quote is None or clean_text(quote) not in clean_text(cited_text):
        return not_enough_result("The quote was not found in the label.")

    return result