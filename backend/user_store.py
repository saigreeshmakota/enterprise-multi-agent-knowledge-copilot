
import os

import psycopg
from psycopg.rows import dict_row
from dotenv import load_dotenv
from psycopg.errors import UniqueViolation


load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL:
    raise RuntimeError("DATABASE_URL is missing from .env")


def initialize_user_table():
    """Create the employee accounts table if it doesn't exist."""

    with psycopg.connect(DATABASE_URL) as connection:
        with connection.cursor() as cursor:
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS employee_users (
                    employee_id VARCHAR(100) PRIMARY KEY,
                    password_hash TEXT NOT NULL,
                    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
                );
            """)


def create_employee(employee_id: str, password_hash: str):
    """Save a new employee account."""

    try:
        with psycopg.connect(DATABASE_URL) as connection:
            with connection.cursor() as cursor:
                cursor.execute(
                    """
                    INSERT INTO employee_users
                    (employee_id, password_hash)
                    VALUES (%s, %s);
                    """,
                    (employee_id, password_hash)
                )

        return True

    except UniqueViolation:
        return False


def get_employee(employee_id: str):
    """Retrieve an employee account by employee ID."""

    with psycopg.connect(
        DATABASE_URL,
        row_factory=dict_row
    ) as connection:

        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT employee_id, password_hash, role
                FROM employee_users
                WHERE employee_id = %s;
                                """,
                (employee_id,)
            )

            return cursor.fetchone()
def add_role_column():
    """Add employee role support to the user table."""

    with psycopg.connect(DATABASE_URL) as connection:
        with connection.cursor() as cursor:
            cursor.execute("""
                ALTER TABLE employee_users
                ADD COLUMN IF NOT EXISTS role
                VARCHAR(20) NOT NULL DEFAULT 'employee';
            """)
        
