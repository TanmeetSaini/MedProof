import os
import psycopg
from dotenv import load_dotenv

load_dotenv()

def get_connection():
    return psycopg.connect(os.getenv("DATABASE_URL"))

def search_drugs(dbConn, name):
    sql = """
        SELECT drug_id, brand_name, generic_name
        FROM drugs
        WHERE brand_name ILIKE %s OR generic_name ILIKE %s
        ORDER BY brand_name
        LIMIT 10
    """
    dbCursor = dbConn.cursor()
    try:
        dbCursor.execute(sql, ("%" + name + "%", "%" + name + "%"))
        return dbCursor.fetchall()
    finally:
        dbCursor.close()