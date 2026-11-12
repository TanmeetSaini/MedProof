from database.db import delete_drug, insert_chunk, insert_drug, insert_section
from services.chunker import chunk_text

SECTIONS = [
    "boxed_warning",
    "indications_and_usage",
    "purpose",
    "active_ingredient",
    "dosage_and_administration",
    "contraindications",
    "warnings_and_cautions",
    "warnings",
    "do_not_use",
    "ask_doctor",
    "ask_doctor_or_pharmacist",
    "when_using",
    "stop_use",
    "adverse_reactions",
    "drug_interactions",
    "pregnancy",
    "pregnancy_or_breast_feeding",
    "pediatric_use",
    "geriatric_use",
    "overdosage",
    "keep_out_of_reach_of_children",
    "mechanism_of_action",
    "clinical_studies",
]

def load_drug(dbConn, fda, embedder, brand_name):
    label = fda.get_label(brand_name)
    set_id = label["set_id"]
    generic_name = label["openfda"]["generic_name"][0]

    dbCursor = dbConn.cursor()
    try:
        delete_drug(dbCursor, set_id)
        drug_id = insert_drug(dbCursor, brand_name, generic_name, set_id)
        chunks_saved = 0
        for section_name in SECTIONS:
            if section_name not in label:
                continue
            section_text = "\n".join(label[section_name])
            section_id = insert_section(dbCursor, drug_id, section_name, section_text)
            for chunk in chunk_text(section_text):
                embedding = embedder.embed(chunk)
                insert_chunk(dbCursor, section_id, chunk, embedding)
                chunks_saved = chunks_saved + 1

        dbConn.commit()
    except Exception:
        dbConn.rollback()
        raise
    finally:
        dbCursor.close()

    return chunks_saved