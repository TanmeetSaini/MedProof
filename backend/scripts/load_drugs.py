import time
from database.db import get_connection, get_drug_names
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

loaded_names = set()
for name in get_drug_names(conn.cursor()):
    loaded_names.add(name.lower())

for brand_name in read_drug_names():
    if brand_name.lower() in loaded_names:
        print(brand_name, "-> already loaded, skipped")
        continue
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