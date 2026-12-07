import pymysql
from flask import abort, redirect, render_template, request, url_for

from .db import get_db


def _member_from_form():
    member = {
        "name": request.form.get("name", "").strip(),
        "email": request.form.get("email", "").strip(),
        "class_year": request.form.get("class_year", "").strip(),
        "major": request.form.get("major", "").strip() or None,
    }
    errors = {}

    for field, label in (
        ("name", "Name"),
        ("email", "Email"),
        ("class_year", "Class year"),
    ):
        if not member[field]:
            errors[field] = f"{label} is required."

    if member["email"] and "@" not in member["email"]:
        errors["email"] = "Enter a valid email address."

    class_year = member["class_year"]
    if class_year:
        if not (
            class_year.isascii()
            and class_year.isdigit()
            and len(class_year) == 4
            and 2020 <= int(class_year) <= 2035
        ):
            errors["class_year"] = (
                "Class year must be a 4-digit integer from 2020 to 2035."
            )
        else:
            member["class_year"] = int(class_year)

    return member, errors


def _member_form(member, errors=None, status=200):
    return (
        render_template(
            "members/form.html",
            member=member,
            errors=errors or {},
        ),
        status,
    )


def _email_exists(email, exclude_member_id=None):
    query = "SELECT member_id FROM members WHERE email = %s"
    parameters = (email,)
    if exclude_member_id is not None:
        query += " AND member_id <> %s"
        parameters += (exclude_member_id,)

    with get_db().cursor() as cursor:
        cursor.execute(query, parameters)
        return cursor.fetchone() is not None


def _is_duplicate_key_error(error):
    return bool(error.args) and error.args[0] == 1062


def register_routes(app):
    @app.get("/")
    def index():
        return render_template("index.html")

    @app.get("/members")
    def members():
        with get_db().cursor() as cursor:
            cursor.execute(
                """
                SELECT member_id, name, email, class_year, major
                FROM members
                ORDER BY name, member_id
                """
            )
            member_rows = cursor.fetchall()
        return render_template("members/list.html", members=member_rows)

    @app.get("/members/new")
    def member_new():
        return _member_form(
            {"name": "", "email": "", "class_year": "", "major": ""}
        )

    @app.post("/members")
    def member_create():
        member, errors = _member_from_form()
        if errors:
            return _member_form(member, errors, 400)
        if _email_exists(member["email"]):
            return _member_form(
                member,
                {"email": "That email is already registered."},
                400,
            )

        connection = get_db()
        try:
            with connection.cursor() as cursor:
                cursor.execute(
                    """
                    INSERT INTO members (name, email, class_year, major)
                    VALUES (%s, %s, %s, %s)
                    """,
                    (
                        member["name"],
                        member["email"],
                        member["class_year"],
                        member["major"],
                    ),
                )
                member_id = cursor.lastrowid
            connection.commit()
        except pymysql.err.IntegrityError as error:
            connection.rollback()
            if _is_duplicate_key_error(error):
                return _member_form(
                    member,
                    {"email": "That email is already registered."},
                    400,
                )
            raise

        return redirect(url_for("member_detail", member_id=member_id))

    @app.get("/members/<int:member_id>")
    def member_detail(member_id):
        with get_db().cursor() as cursor:
            cursor.execute(
                """
                SELECT member_id, name, email, class_year, major
                FROM members
                WHERE member_id = %s
                """,
                (member_id,),
            )
            member = cursor.fetchone()
        if member is None:
            abort(404)
        return render_template("members/detail.html", member=member)

    @app.get("/members/<int:member_id>/edit")
    def member_edit(member_id):
        with get_db().cursor() as cursor:
            cursor.execute(
                """
                SELECT member_id, name, email, class_year, major
                FROM members
                WHERE member_id = %s
                """,
                (member_id,),
            )
            member = cursor.fetchone()
        if member is None:
            abort(404)
        return _member_form(member)

    @app.post("/members/<int:member_id>/edit")
    def member_update(member_id):
        with get_db().cursor() as cursor:
            cursor.execute(
                """
                SELECT member_id, name, email, class_year, major
                FROM members
                WHERE member_id = %s
                """,
                (member_id,),
            )
            existing_member = cursor.fetchone()
        if existing_member is None:
            abort(404)

        member, errors = _member_from_form()
        member["member_id"] = member_id
        if errors:
            return _member_form(member, errors, 400)
        if _email_exists(member["email"], exclude_member_id=member_id):
            return _member_form(
                member,
                {"email": "That email is already registered."},
                400,
            )

        connection = get_db()
        try:
            with connection.cursor() as cursor:
                cursor.execute(
                    """
                    UPDATE members
                    SET name = %s, email = %s, class_year = %s, major = %s
                    WHERE member_id = %s
                    """,
                    (
                        member["name"],
                        member["email"],
                        member["class_year"],
                        member["major"],
                        member_id,
                    ),
                )
            connection.commit()
        except pymysql.err.IntegrityError as error:
            connection.rollback()
            if _is_duplicate_key_error(error):
                return _member_form(
                    member,
                    {"email": "That email is already registered."},
                    400,
                )
            raise

        return redirect(url_for("member_detail", member_id=member_id))

    @app.post("/members/<int:member_id>/delete")
    def member_delete(member_id):
        with get_db().cursor() as cursor:
            cursor.execute(
                """
                SELECT member_id, name, email, class_year, major
                FROM members
                WHERE member_id = %s
                """,
                (member_id,),
            )
            member = cursor.fetchone()
        if member is None:
            abort(404)

        with get_db().cursor() as cursor:
            cursor.execute(
                "SELECT signup_id FROM signups WHERE member_id = %s LIMIT 1",
                (member_id,),
            )
            has_signups = cursor.fetchone() is not None
        if has_signups:
            return (
                render_template(
                    "members/detail.html",
                    member=member,
                    error="Remove this member's signups first.",
                ),
                409,
            )

        connection = get_db()
        try:
            with connection.cursor() as cursor:
                cursor.execute(
                    "DELETE FROM members WHERE member_id = %s",
                    (member_id,),
                )
            connection.commit()
        except pymysql.err.IntegrityError as error:
            connection.rollback()
            if error.args and error.args[0] == 1451:
                return (
                    render_template(
                        "members/detail.html",
                        member=member,
                        error="Remove this member's signups first.",
                    ),
                    409,
                )
            raise

        return redirect(url_for("members"))

    @app.errorhandler(404)
    def not_found(_error):
        return render_template("404.html"), 404
