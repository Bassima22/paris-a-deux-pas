import os
import psycopg
from dotenv import load_dotenv

load_dotenv()

def get_connection():
    return psycopg.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=5432,
        dbname="paris_db",
        user=os.environ["DB_USER"],
        password=os.environ["DB_PASSWORD"]
    )

if __name__ == "__main__":
    with get_connection() as conn:
        print("Database connection successful!")