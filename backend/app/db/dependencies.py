from collections.abc import Generator

import psycopg

from app.db.database import get_connection, get_test_connection


def get_db() -> Generator[psycopg.Connection, None, None]:
    with get_connection() as conn:
        yield conn


def get_test_db() -> Generator[psycopg.Connection, None, None]:
    with get_test_connection() as conn:
        yield conn