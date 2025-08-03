from psycopg2.pool import SimpleConnectionPool
from psycopg2.extras import DictCursor
from contextlib import contextmanager
import psycopg2

DB_CONFIG = {
    'dbname': 'cow2025',
    'user': 'postgres',
    'host': 'localhost',
    'password': '12345',
    'port': '5432'
}

# Initialize connection pool
connection_pool = SimpleConnectionPool(
    minconn=1,
    maxconn=10,
    cursor_factory=DictCursor,
    **DB_CONFIG
)

@contextmanager
def get_db_connection():
    conn = None
    try:
        conn = connection_pool.getconn()
        yield conn
    except psycopg2.DatabaseError as e:
        print(f"Database error: {e}")
        if conn:
            conn.rollback()
        raise e
    finally:
        if conn:
            connection_pool.putconn(conn)

@contextmanager
def get_db_cursor():
    with get_db_connection() as conn:
        cursor = conn.cursor()
        try:
            yield cursor  # Only yield cursor since connection is managed by pool
        finally:
            cursor.close()

# Replace getuserCOW with this implementation
@contextmanager
def getuserCOW():
    with get_db_cursor() as cur:
        yield cur