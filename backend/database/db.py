import os
import psycopg
from dotenv import load_dotenv

load_dotenv()

def get_connection():
    return psycopg.connect(os.getenv("DATABASE_URL"))

def search_drugs(dbCursor, name):
    sql = """
        SELECT drug_id, brand_name, generic_name
        FROM drugs
        WHERE brand_name ILIKE %s OR generic_name ILIKE %s
        ORDER BY
            CASE WHEN brand_name ILIKE %s THEN 0 ELSE 1 END,
            brand_name ASC
        LIMIT 10
    """
    pattern = "%" + name + "%"
    starts_with = name + "%"
    dbCursor.execute(sql, (pattern, pattern, starts_with))
    rows = dbCursor.fetchall()
    return rows

def get_drug_names(dbCursor):
    sql = """
        SELECT brand_name
        FROM drugs
    """
    dbCursor.execute(sql)
    rows = dbCursor.fetchall()
    names = []
    for row in rows:
        names.append(row[0])
    return names

def delete_drug(dbCursor, set_id):
    sql = """
        DELETE FROM drugs
        WHERE set_id = %s
    """
    dbCursor.execute(sql, (set_id,))

def insert_drug(dbCursor, brand_name, generic_name, set_id):
    sql = """
        INSERT INTO drugs (brand_name, generic_name, set_id)
        VALUES (%s, %s, %s)
        RETURNING drug_id
    """
    dbCursor.execute(sql, (brand_name, generic_name, set_id))
    row = dbCursor.fetchone()
    return row[0]

def insert_section(dbCursor, drug_id, section_name, section_text):
    sql = """
        INSERT INTO label_sections (drug_id, section_name, section_text)
        VALUES (%s, %s, %s)
        RETURNING section_id
    """
    dbCursor.execute(sql, (drug_id, section_name, section_text))
    row = dbCursor.fetchone()
    return row[0]

def insert_chunk(dbCursor, section_id, chunk_text, embedding):
    sql = """
        INSERT INTO chunks (section_id, chunk_text, embedding)
        VALUES (%s, %s, %s::vector)
    """
    dbCursor.execute(sql, (section_id, chunk_text, embedding))

def search_chunks(dbCursor, drug_id, embedding, limit=5):
    sql = """
        SELECT chunks.chunk_id,
               label_sections.section_name,
               chunks.chunk_text,
               1 - (chunks.embedding <=> %s::vector) AS similarity
        FROM chunks
        INNER JOIN label_sections
        ON chunks.section_id = label_sections.section_id
        WHERE label_sections.drug_id = %s
        ORDER BY chunks.embedding <=> %s::vector
        LIMIT %s
    """
    dbCursor.execute(sql, (embedding, drug_id, embedding, limit))
    rows = dbCursor.fetchall()
    return rows

def insert_claim_check(dbCursor, drug_id, claim_text, verdict, chunk_id, quote, explanation, response_time_ms):
    sql = """
        INSERT INTO claim_checks (drug_id, claim_text, verdict, chunk_id, quote, explanation, response_time_ms)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
        RETURNING check_id
    """
    dbCursor.execute(sql, (drug_id, claim_text, verdict, chunk_id, quote, explanation, response_time_ms))
    row = dbCursor.fetchone()
    return row[0]

def search_labels(dbCursor, text, limit=20):
    sql = """
        SELECT brand_name, section_name, snippet
        FROM (
            SELECT DISTINCT ON (drugs.drug_id)
                   drugs.brand_name,
                   label_sections.section_name,
                   ts_headline('english', chunks.chunk_text, query, 'StartSel=@@, StopSel=@@') AS snippet,
                   ts_rank(chunks.search_text, query) AS rank
            FROM chunks
            INNER JOIN label_sections ON chunks.section_id = label_sections.section_id
            INNER JOIN drugs ON label_sections.drug_id = drugs.drug_id,
                 websearch_to_tsquery('english', %s) AS query
            WHERE chunks.search_text @@ query
            ORDER BY drugs.drug_id, rank DESC
        ) AS best
        ORDER BY rank DESC
        LIMIT %s
    """
    dbCursor.execute(sql, (text, limit))
    rows = dbCursor.fetchall()
    return rows

def search_labels_by_meaning(dbCursor, embedding, min_similarity=0.68, limit=20):
    sql = """
        SELECT brand_name, section_name, chunk_text
        FROM (
            SELECT DISTINCT ON (drugs.drug_id)
                   drugs.brand_name,
                   label_sections.section_name,
                   chunks.chunk_text,
                   1 - (chunks.embedding <=> %s::vector) AS similarity
            FROM chunks
            INNER JOIN label_sections ON chunks.section_id = label_sections.section_id
            INNER JOIN drugs ON label_sections.drug_id = drugs.drug_id
            WHERE length(chunks.chunk_text) >= 50
            ORDER BY drugs.drug_id, chunks.embedding <=> %s::vector
        ) AS best
        WHERE similarity >= %s
        ORDER BY similarity DESC
        LIMIT %s
    """
    dbCursor.execute(sql, (embedding, embedding, min_similarity, limit))
    rows = dbCursor.fetchall()
    return rows
