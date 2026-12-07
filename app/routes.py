from flask import render_template


def register_routes(app):
    @app.get("/")
    def index():
        return render_template("index.html")
