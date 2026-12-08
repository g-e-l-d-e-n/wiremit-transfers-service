import os
from pathlib import Path

import psycopg
import pytest

from app.main import create_app

DB_DIR = Path(__file__).resolve().parent.parent / "db"


@pytest.fixture
def reset_database():
    """Rebuild the schema and sample data before each API test."""
    url = os.environ.get("DATABASE_URL", "")
    db_name = url.rsplit("/", 1)[-1]
    if "test" not in db_name:
        pytest.exit(
            "Refusing to run: DATABASE_URL must point to a database with 'test' in its name",
            returncode=1,
        )
    with psycopg.connect(url, autocommit=True) as conn:
        conn.execute((DB_DIR / "schema.sql").read_text(encoding="utf-8"))
        conn.execute((DB_DIR / "seed.sql").read_text(encoding="utf-8"))


@pytest.fixture
def client(reset_database):
    return create_app().test_client()