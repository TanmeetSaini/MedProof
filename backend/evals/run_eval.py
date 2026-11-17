import csv
import sys
import time
from database.db import get_connection, search_chunks, search_drugs
from providers.embeddings import FastEmbedProvider
from providers.llm import GroqProvider
from services.checker import VERDICTS, check_claim

def read_claims(split):
    claims = []
    with open("evals/claims.csv") as file:
        reader = csv.DictReader(file)
        for row in reader:
            if row["split"] == split:
                claims.append(row)
    return claims

def find_drug_id(dbCursor, brand_name):
    rows = search_drugs(dbCursor, brand_name)
    for row in rows:
        if row[1] == brand_name:
            return row[0]
    return None

def main():
    if len(sys.argv) < 2:
        print("Please enter a split.")
        return
    
    split = sys.argv[1]
    claims = read_claims(split)
    if len(claims) == 0:
        print("No claims found for this split.")
        return
    
    dbConn = get_connection()
    dbCursor = dbConn.cursor()
    embedder = FastEmbedProvider()
    llm = GroqProvider()
    correct_count = 0
    retrieval_checked = 0
    retrieval_correct = 0
    verdict_totals = {}
    verdict_correct = {}
    for verdict in VERDICTS:
        verdict_totals[verdict] = 0
        verdict_correct[verdict] = 0

    for row in claims:
        claim_text = row["claim"]
        drug_name = row["drug"]
        expected = row["expected_verdict"]

        drug_id = find_drug_id(dbCursor, drug_name)
        if drug_id is None:
            raise ValueError("Drug not found: " + drug_name)

        embedding = embedder.embed(claim_text)
        chunks = search_chunks(dbCursor, drug_id, embedding)
        result = check_claim(claim_text, chunks, llm)

        predicted = result["verdict"]
        verdict_totals[expected] += 1

        if predicted == expected:
            correct_count += 1
            verdict_correct[expected] += 1
            mark = "ok"
        else:
            mark = "WRONG"

        print(mark, drug_name, "|", claim_text)
        print("  Expected:", expected, "| Got:", predicted)

        # check if correct label section was found
        if row["expected_sections"] != "":
            expected_sections = row["expected_sections"].split("|")
            retrieval_checked += 1

            for chunk in chunks:
                if chunk[1] in expected_sections:
                    retrieval_correct += 1
                    break

        # for groq rate limits
        time.sleep(15)

    dbConn.close()

    print()
    print("Split:", split, "(" + str(len(claims)), "claims)")

    accuracy = round(100 * correct_count / len(claims))
    print("Verdict accuracy:", correct_count, "/", len(claims), "=", accuracy, "%")

    for verdict in VERDICTS:
        print("  ", verdict + ":", verdict_correct[verdict], "/", verdict_totals[verdict])

    if retrieval_checked > 0:
        retrieval_accuracy = round(100 * retrieval_correct / retrieval_checked)
        print("Retrieval accuracy:", retrieval_correct, "/", retrieval_checked, "=", retrieval_accuracy, "%")
    else:
        print("Retrieval accuracy: No sections to check.")

if __name__ == "__main__":
    main()