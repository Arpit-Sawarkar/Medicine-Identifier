import os
import psycopg2
from dotenv import load_dotenv
load_dotenv()
def get_db_connection():
    try:
        return psycopg2.connect(
            os.getenv("DATABASE_URL"),
            sslmode="require")
    except psycopg2.Error as error:
        print("Database connection error:", error)
        return None
