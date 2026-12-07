import os
from pathlib import Path

from dotenv import load_dotenv
from flask import Flask


def create_app():
    project_root = Path(__file__).resolve().parent.parent
    load_dotenv(project_root / ".env")

    app = Flask(__name__)
    app.config.from_mapping(
        DB_HOST=os.environ.get("DB_HOST"),
        DB_USER=os.environ.get("DB_USER"),
        DB_PASSWORD=os.environ.get("DB_PASSWORD"),
        DB_NAME=os.environ.get("DB_NAME"),
        SECRET_KEY=os.environ.get("SECRET_KEY"),
    )

    from .db import close_db
    from .routes import register_routes

    app.teardown_appcontext(close_db)
    register_routes(app)
    return app
