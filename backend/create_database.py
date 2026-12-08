
import os
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

db_url = URL.create(
    drivername="postgresql+psycopg",
    username=os.getenv("DB_USER", "postgres"),
    password=os.getenv("DB_PASSWORD"),
    host=os.getenv("DB_HOST", "localhost"),
    port=int(os.getenv("DB_PORT", "5432")),
    database="postgres",
)

target_db = os.getenv("DB_NAME", "growthmind_ai")

engine = create_engine(db_url, isolation_level="AUTOCOMMIT")

try:
    with engine.connect() as connection:
        exists = connection.execute(
            text("SELECT 1 FROM pg_database WHERE datname = :name"),
            {"name": target_db},
        ).scalar()

        if exists:
            print(f"Database '{target_db}' already exists.")
        else:
            safe_name = '"' + target_db.replace('"', '""') + '"'
            connection.execute(text(f"CREATE DATABASE {safe_name}"))
            print(f"Database '{target_db}' created successfully.")

except Exception as exc:
    print("Database creation failed:", str(exc).splitlines()[0])
    print("Check whether this PostgreSQL user has permission to create databases.")
finally:
    engine.dispose()
