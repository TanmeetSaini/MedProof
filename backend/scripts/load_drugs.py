import time
from database.db import get_connection
from providers.embeddings import FastEmbedProvider
from providers.fda import DrugNotFoundError, FDAClient, FDADataError
from services.loader import load_drug

def read_drug_names():
    names = []
    file = open("scripts/drugs.txt")
    for line in file:
        line = line.strip()
        if line == "" or line.startswith("#"):
            continue
        names.append(line)
    file.close()
    return names

conn = get_connection()
fda = FDAClient()
embedder = FastEmbedProvider()

for brand_name in read_drug_names():
    try:
        chunks_saved = load_drug(conn, fda, embedder, brand_name)
        print(brand_name, "->", chunks_saved, "chunks")
    except DrugNotFoundError:
        print(brand_name, "-> not found, skipped")
    except FDADataError:
        time.sleep(2)
        try:
            chunks_saved = load_drug(conn, fda, embedder, brand_name)
            print(brand_name, "->", chunks_saved, "chunks (second try)")
        except FDADataError:
            print(brand_name, "-> openFDA error again, run later")

conn.close()