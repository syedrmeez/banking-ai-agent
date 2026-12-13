import os
from config import config
from urllib.parse import urlparse
import psycopg
from psycopg.rows import dict_row

def get_connection():
    """Get a database connection to Neon/Postgres"""
    db_url = config.DATABASE_URL
    if not db_url:
        raise ValueError("DATABASE_URL or NEON_DATABASE_URL not set in environment. Please configure your Neon database connection.")
    conn = psycopg.connect(db_url, row_factory=dict_row)
    return conn

def init_db():
    """Initialize database with schema"""
    conn = get_connection()
    try:
        with open(os.path.join(os.path.dirname(__file__), 'schema.sql'), 'r') as f:
            schema_sql = f.read()
        with conn.cursor() as cur:
            cur.execute(schema_sql)
        conn.commit()
        print(f"Database initialized on Neon/Postgres")
    finally:
        conn.close()

def execute_query(query, params=(), fetch_one=False, fetch_all=False):
    """Execute a parameterized query safely"""
    conn = get_connection()
    try:
        # Convert SQLite-style ? to Postgres %s if needed
        if '?' in query and '%s' not in query:
            query = query.replace('?', '%s')
        cur = conn.cursor()
        cur.execute(query, params)
        if fetch_one:
            result = cur.fetchone()
            conn.close()
            return dict(result) if result else None
        elif fetch_all:
            results = cur.fetchall()
            conn.close()
            return [dict(r) for r in results]
        else:
            conn.commit()
            try:
                if cur.rowcount >= 0:
                    # Try to get lastrowid equivalent not straightforward in Postgres
                    lastrowid = cur.rowcount
                else:
                    lastrowid = None
            except Exception:
                lastrowid = None
            conn.close()
            return lastrowid
    except Exception as e:
        conn.close()
        raise e
