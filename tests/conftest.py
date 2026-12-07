import os
from pathlib import Path

import pymysql
import pytest
from dotenv import load_dotenv

from app import create_app


PROJECT_ROOT = Path(__file__).resolve().parents[1]
UNSAFE_DATABASE_NAMES = {
    "club_events",
    "information_schema",
    "mysql",
    "performance_schema",
    "sys",
}


@pytest.fixture(scope="session")
def mysql_settings():
    load_dotenv(PROJECT_ROOT / ".env")

    test_db_name = os.environ.get("TEST_DB_NAME", "").strip()
    app_db_name = os.environ.get("DB_NAME", "").strip()
    if not test_db_name:
        pytest.fail("Set TEST_DB_NAME to a dedicated MySQL test database.", pytrace=False)
    if test_db_name.casefold() in UNSAFE_DATABASE_NAMES:
        pytest.fail(
            "TEST_DB_NAME cannot be club_events or a MySQL system database.",
            pytrace=False,
        )
    if app_db_name and test_db_name.casefold() == app_db_name.casefold():
        pytest.fail(
            "TEST_DB_NAME must differ from DB_NAME; refusing to reset the app database.",
            pytrace=False,
        )

    required = ("DB_HOST", "DB_USER", "DB_PASSWORD")
    missing = [key for key in required if key not in os.environ]
    if missing:
        pytest.fail(
            f"Set {', '.join(missing)} in the environment or .env.",
            pytrace=False,
        )

    return {
        "host": os.environ["DB_HOST"],
        "user": os.environ["DB_USER"],
        "password": os.environ["DB_PASSWORD"],
        "database": test_db_name,
    }


def _connect_to_test_database(mysql_settings):
    try:
        return pymysql.connect(
            **mysql_settings,
            charset="utf8mb4",
            cursorclass=pymysql.cursors.DictCursor,
        )
    except pymysql.MySQLError as error:
        pytest.fail(
            "Could not connect to TEST_DB_NAME. Confirm the dedicated test "
            f"database exists and the MySQL credentials are valid ({type(error).__name__}).",
            pytrace=False,
        )


@pytest.fixture(autouse=True)
def reset_test_database(mysql_settings):
    connection = _connect_to_test_database(mysql_settings)
    try:
        with connection.cursor() as cursor:
            for table in ("signups", "events", "members"):
                cursor.execute(f"DROP TABLE IF EXISTS {table}")

        for path in (PROJECT_ROOT / "db/schema.sql", PROJECT_ROOT / "db/seed.sql"):
            statements = path.read_text(encoding="utf-8").split(";")
            with connection.cursor() as cursor:
                for statement in statements:
                    if statement.strip():
                        cursor.execute(statement)
        connection.commit()
    finally:
        connection.close()


@pytest.fixture
def app(mysql_settings, reset_test_database):
    app = create_app()
    app.config.update(
        DB_NAME=mysql_settings["database"],
        SECRET_KEY="pytest-integration-tests",
        TESTING=True,
    )
    return app


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def mysql_connection(mysql_settings, reset_test_database):
    connection = _connect_to_test_database(mysql_settings)
    connection.autocommit(True)
    try:
        yield connection
    finally:
        connection.close()
