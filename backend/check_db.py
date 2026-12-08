
import os


from pathlib import Path
from dotenv import load_dotenv
import os

env_path = Path(__file__).resolve().parent / ".env"

print("Backend folder:", Path(__file__).resolve().parent)
print(".env file exists:", env_path.is_file())

load_dotenv(env_path, override=True)

print("DB_PASSWORD found:", bool(os.getenv("DB_PASSWORD")))
print("DATABASE_URL found:", bool(os.getenv("DATABASE_URL")))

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
    database=os.getenv("DB_NAME", "growthmind_ai"),
)

if not os.getenv("DB_PASSWORD"):
    raise RuntimeError(
        "DB_PASSWORD missing hai. Backend/.env file check karo."
    )

engine = create_engine(db_url, pool_pre_ping=True)

try:
    with engine.connect() as connection:
        result = connection.execute(
            text("SELECT current_database(), version()")
        ).one()

        print("PostgreSQL connection successful!")
        print("Database:", result[0])
        print("Server:", result[1].split(",")[0])
except Exception as exc:
    print("Database connection failed.")
    print("Error:", str(exc).splitlines()[0])
finally:
    engine.dispose()
