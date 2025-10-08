# db_viewer.py

import psycopg2
import os
from dotenv import load_dotenv
import pandas as pd

# Load DB credentials from .env
load_dotenv()

def get_connection():
    return psycopg2.connect(
        dbname=os.getenv("DB_NAME", "personal_research"),
        user=os.getenv("DB_USER", "postgres"),
        password=os.getenv("DB_PASS", ""),
        host=os.getenv("DB_HOST", "localhost"),
        port=os.getenv("DB_PORT", "5432"),
    )

def fetch_table(table_name, limit=10):
    conn = get_connection()
    if table_name == "article_topics":
        query = f"SELECT * FROM {table_name} LIMIT {limit};"
    else:
        query = f"SELECT * FROM {table_name} ORDER BY id DESC LIMIT {limit};"
    df = pd.read_sql_query(query, conn)
    conn.close()
    return df

def fetch_youtube_entries(limit=5):
    conn = get_connection()
    query = f"""
    SELECT a.id, a.title, a.url, LEFT(a.content, 200) AS snippet
    FROM articles a
    WHERE a.title ILIKE '%YOUTUBE%'
    ORDER BY a.id DESC
    LIMIT {limit};
    """
    df = pd.read_sql_query(query, conn)
    conn.close()
    return df


if __name__ == "__main__":
    print("🔹 DB Viewer - Personal Research Assistant 🔹\n")

    for table in ["topics", "articles", "sources", "research_results", "research_notes", "article_topics"]:
        try:
            df = fetch_table(table, limit=5)
            print(f"\n📌 Table: {table}")
            print(df)
        except Exception as e:
            print(f"\n⚠️ Could not fetch from {table}: {e}")
            
print("\n📌 YouTube Articles")
print(fetch_youtube_entries(5))
