import psycopg2
from datetime import datetime
from dotenv import load_dotenv
import os

# Load environment variables from .env
load_dotenv()

# --- DB CONNECTION ---
def get_connection():
    return psycopg2.connect(
        dbname=os.getenv("DB_NAME", "personal_research"),
        user=os.getenv("DB_USER", "postgres"),
        password=os.getenv("DB_PASS", ""),
        host=os.getenv("DB_HOST", "localhost"),
        port=os.getenv("DB_PORT", "5432"),
    )

# --- INIT DB (ensure tables exist) ---
def init_db():
    conn = get_connection()
    cur = conn.cursor()

    # Topics
    cur.execute("""
    CREATE TABLE IF NOT EXISTS topics (
        id SERIAL PRIMARY KEY,
        name TEXT UNIQUE NOT NULL,
        created_at TIMESTAMP DEFAULT NOW()
    );
    """)

    # Sources
    cur.execute("""
    CREATE TABLE IF NOT EXISTS sources (
        id SERIAL PRIMARY KEY,
        source_name TEXT NOT NULL,
        source_url TEXT,
        raw_text TEXT,
        retrieved_at TIMESTAMP DEFAULT NOW()
    );
    """)

    # Articles
    cur.execute("""
    CREATE TABLE IF NOT EXISTS articles (
        id SERIAL PRIMARY KEY,
        title TEXT NOT NULL,
        content TEXT,
        source_id INTEGER REFERENCES sources(id) ON DELETE CASCADE,
        created_at TIMESTAMP DEFAULT NOW()
    );
    """)

    # Link: Article <-> Topic
    cur.execute("""
    CREATE TABLE IF NOT EXISTS article_topics (
        id SERIAL PRIMARY KEY,
        article_id INTEGER REFERENCES articles(id) ON DELETE CASCADE,
        topic_id INTEGER REFERENCES topics(id) ON DELETE CASCADE
    );
    """)

    # Research results
    cur.execute("""
    CREATE TABLE IF NOT EXISTS research_results (
        id SERIAL PRIMARY KEY,
        article_id INTEGER REFERENCES articles(id) ON DELETE CASCADE,
        summary TEXT,
        insights TEXT,
        created_at TIMESTAMP DEFAULT NOW()
    );
    """)

    # Notes
    cur.execute("""
    CREATE TABLE IF NOT EXISTS research_notes (
        id SERIAL PRIMARY KEY,
        topic_id INTEGER REFERENCES topics(id) ON DELETE CASCADE,
        note TEXT,
        created_at TIMESTAMP DEFAULT NOW()
    );
    """)

    conn.commit()
    cur.close()
    conn.close()


# --- TOPICS ---
def get_or_create_topic(topic_name):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("SELECT id FROM topics WHERE topic_name = %s;", (topic_name,))
    row = cur.fetchone()
    if row:
        topic_id = row[0]
    else:
        cur.execute(
            "INSERT INTO topics (topic_name, created_at) VALUES (%s, %s) RETURNING id;",
            (topic_name, datetime.now())
        )
        topic_id = cur.fetchone()[0]

    conn.commit()
    cur.close()
    conn.close()
    return topic_id



# --- ARTICLES ---
def save_article(title, content, url=None, summary=None):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        INSERT INTO articles (title, url, content, summary, date_added)
        VALUES (%s, %s, %s, %s, %s)
        RETURNING id;
        """,
        (title, url, content, summary, datetime.now())
    )
    article_id = cur.fetchone()[0]
    conn.commit()
    cur.close()
    conn.close()
    return article_id


# --- SOURCES ---
def save_source(article_id, source_name, source_url=None, raw_text=None):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        INSERT INTO sources (article_id, source_name, source_url, raw_text, retrieved_at)
        VALUES (%s, %s, %s, %s, %s)
        RETURNING id;
        """,
        (article_id, source_name, source_url, raw_text, datetime.now())
    )
    source_id = cur.fetchone()[0]
    conn.commit()
    cur.close()
    conn.close()
    return source_id



# --- RESEARCH RESULTS ---
def save_research_result(topic_name, summary):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        INSERT INTO research_results (topic, summary, created_at)
        VALUES (%s, %s, %s)
        RETURNING id;
        """,
        (topic_name, summary, datetime.now())
    )
    result_id = cur.fetchone()[0]
    conn.commit()
    cur.close()
    conn.close()
    return result_id



# --- NOTES ---
def save_research_note(topic_id, note):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        INSERT INTO research_notes (topic_id, note, created_at)
        VALUES (%s, %s, %s)
        RETURNING id;
        """,
        (topic_id, note, datetime.now())
    )
    note_id = cur.fetchone()[0]
    conn.commit()
    cur.close()
    conn.close()
    return note_id


def get_existing_results(topic_name):
    """
    Check if a topic already has research results in the DB.
    Returns a list of summaries (if any).
    """
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT summary, created_at 
        FROM research_results
        WHERE topic = %s
        ORDER BY created_at DESC;
    """, (topic_name,))
    rows = cur.fetchall()
    conn.close()
    return rows
