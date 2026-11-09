import pytest

from app.db.database import get_test_connection


@pytest.fixture(autouse=True)
def clean_test_database():
    with get_test_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute("TRUNCATE TABLE products RESTART IDENTITY")

    yield

    with get_test_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute("TRUNCATE TABLE products RESTART IDENTITY")