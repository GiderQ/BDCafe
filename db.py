import psycopg2

DB_CONFIG = {
    "host": "localhost",
    "database": "LessonDB",
    "user": "postgres",
    "password": "1337",
    "port": 5432
}

def get_conn():
    return psycopg2.connect(**DB_CONFIG)
