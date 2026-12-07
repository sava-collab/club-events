import pymysql
from flask import current_app, g


class DatabaseConfigurationError(RuntimeError):
    pass


class DatabaseConnectionError(RuntimeError):
    pass


def get_db():
    if "db" not in g:
        config_keys = ("DB_HOST", "DB_USER", "DB_PASSWORD", "DB_NAME")
        missing = [key for key in config_keys if current_app.config.get(key) is None]
        if missing:
            raise DatabaseConfigurationError(
                f"Missing database configuration: {', '.join(missing)}."
            )

        try:
            g.db = pymysql.connect(
                host=current_app.config["DB_HOST"],
                user=current_app.config["DB_USER"],
                password=current_app.config["DB_PASSWORD"],
                database=current_app.config["DB_NAME"],
                charset="utf8mb4",
                cursorclass=pymysql.cursors.DictCursor,
            )
        except pymysql.MySQLError:
            raise DatabaseConnectionError(
                "Could not connect to the configured MySQL database. "
                "Check DB_HOST, DB_USER, DB_PASSWORD, and DB_NAME."
            ) from None

    return g.db


def close_db(_error=None):
    connection = g.pop("db", None)
    if connection is not None:
        connection.close()
