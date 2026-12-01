import os
import psycopg
import pytest
from database.db import search_chunks, search_drugs, search_labels

TEST_DATABASE_URL = os.getenv("TEST_DATABASE_URL")
pytestmark = pytest.mark.skipif(TEST_DATABASE_URL is None, reason="TEST_DATABASE_URL is not set")

CLOSE_VECTOR = [0.5] * 384
FAR_VECTOR = [-0.5] * 384

@pytest.fixture
def conn():
    conn = psycopg.connect(TEST_DATABASE_URL)
    yield conn
    conn.rollback()
    conn.close()

# adds a fake drug with one label section and two chunks
def add_test_drug(cursor):
    cursor.execute("INSERT INTO drugs (brand_name, generic_name, set_id) VALUES ('Testdrug', 'TESTAMINE', 'test-set-id') RETURNING drug_id")
    drug_id = cursor.fetchone()[0]
    cursor.execute("INSERT INTO label_sections (drug_id, section_name, section_text) VALUES (%s, 'warnings', 'May cause headaches.') RETURNING section_id", (drug_id,))
    section_id = cursor.fetchone()[0]
    cursor.execute("INSERT INTO chunks (section_id, chunk_text, embedding) VALUES (%s, 'Testdrug may cause headaches.', %s::vector) RETURNING chunk_id", (section_id, CLOSE_VECTOR))
    close_chunk_id = cursor.fetchone()[0]
    cursor.execute("INSERT INTO chunks (section_id, chunk_text, embedding) VALUES (%s, 'Take with food.', %s::vector) RETURNING chunk_id", (section_id, FAR_VECTOR))
    far_chunk_id = cursor.fetchone()[0]

    return drug_id, close_chunk_id, far_chunk_id

def test_search_drugs_finds_drug(conn):
    cursor = conn.cursor()
    drug_id, close_chunk_id, far_chunk_id = add_test_drug(cursor)
    rows = search_drugs(cursor, "testd")
    assert rows[0][0] == drug_id

def test_search_chunks_puts_closest_first(conn):
    cursor = conn.cursor()
    drug_id, close_chunk_id, far_chunk_id = add_test_drug(cursor)
    rows = search_chunks(cursor, drug_id, CLOSE_VECTOR)
    assert rows[0][0] == close_chunk_id
    assert rows[1][0] == far_chunk_id

def test_search_labels_finds_word(conn):
    cursor = conn.cursor()
    add_test_drug(cursor)
    rows = search_labels(cursor, "testdrug")
    assert rows[0][0] == "Testdrug"
    assert rows[0][1] == "warnings"
    assert "@@Testdrug@@" in rows[0][2]