from datetime import date

import pymysql
from flask import abort, redirect, render_template, request, url_for

from .db import get_db

_EVENT_SELECT = """
    SELECT
        e.event_id,
        e.title,
        e.`date`,
        e.location,
        e.capacity,
        e.description,
        COALESCE(signup_counts.signup_count, 0) AS signup_count,
        e.capacity - COALESCE(signup_counts.signup_count, 0) AS remaining_capacity
    FROM events AS e
    LEFT JOIN (
        SELECT event_id, COUNT(*) AS signup_count
        FROM signups
        GROUP BY event_id
    ) AS signup_counts ON signup_counts.event_id = e.event_id
"""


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


def _event_from_form(current_event_date=None):
    event = {
        "title": request.form.get("title", "").strip(),
        "date": request.form.get("date", "").strip(),
        "location": request.form.get("location", "").strip(),
        "capacity": request.form.get("capacity", "").strip(),
        "description": request.form.get("description", "").strip() or None,
    }
    errors = {}

    for field, label in (
        ("title", "Title"),
        ("date", "Date"),
        ("location", "Location"),
        ("capacity", "Capacity"),
    ):
        if not event[field]:
            errors[field] = f"{label} is required."

    event_date = None
    if event["date"]:
        try:
            event_date = date.fromisoformat(event["date"])
        except ValueError:
            errors["date"] = "Enter a valid event date."
        else:
            if event_date.isoformat() != event["date"]:
                errors["date"] = "Enter a valid event date."
            elif event_date < date.today() and event_date != current_event_date:
                errors["date"] = "Event date can't be in the past."

    capacity = event["capacity"]
    valid_capacity = bool(capacity) and capacity.isascii() and capacity.isdigit()
    valid_capacity = valid_capacity and len(capacity) <= 10
    if valid_capacity:
        capacity_value = int(capacity)
        valid_capacity = 0 < capacity_value <= 2147483647

    if capacity and not valid_capacity:
        errors["capacity"] = "Capacity must be a positive whole number."
    elif capacity:
        event["capacity"] = capacity_value

    return event, errors


def _event_form(event, errors=None, status=200):
    return (
        render_template(
            "events/form.html",
            event=event,
            errors=errors or {},
        ),
        status,
    )


def _get_event(event_id):
    with get_db().cursor() as cursor:
        cursor.execute(
            _EVENT_SELECT + " WHERE e.event_id = %s",
            (event_id,),
        )
        return cursor.fetchone()


def _event_signup_count(event_id):
    with get_db().cursor() as cursor:
        cursor.execute(
            "SELECT COUNT(*) AS signup_count FROM signups WHERE event_id = %s",
            (event_id,),
        )
        return cursor.fetchone()["signup_count"]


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

    @app.get("/events")
    def events():
        with get_db().cursor() as cursor:
            cursor.execute(_EVENT_SELECT + " ORDER BY e.`date`, e.event_id")
            event_rows = cursor.fetchall()
        return render_template("events/list.html", events=event_rows)

    @app.get("/events/new")
    def event_new():
        return _event_form(
            {
                "title": "",
                "date": "",
                "location": "",
                "capacity": "",
                "description": "",
            }
        )

    @app.post("/events")
    def event_create():
        event, errors = _event_from_form()
        if errors:
            return _event_form(event, errors, 400)

        connection = get_db()
        with connection.cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO events (title, `date`, location, capacity, description)
                VALUES (%s, %s, %s, %s, %s)
                """,
                (
                    event["title"],
                    event["date"],
                    event["location"],
                    event["capacity"],
                    event["description"],
                ),
            )
            event_id = cursor.lastrowid
        connection.commit()
        return redirect(url_for("event_detail", event_id=event_id))

    @app.get("/events/<int:event_id>")
    def event_detail(event_id):
        event = _get_event(event_id)
        if event is None:
            abort(404)
        return render_template("events/detail.html", event=event)

    @app.get("/events/<int:event_id>/edit")
    def event_edit(event_id):
        event = _get_event(event_id)
        if event is None:
            abort(404)
        return _event_form(event)

    @app.post("/events/<int:event_id>/edit")
    def event_update(event_id):
        existing_event = _get_event(event_id)
        if existing_event is None:
            abort(404)

        event, errors = _event_from_form(existing_event["date"])
        event["event_id"] = event_id
        if errors:
            return _event_form(event, errors, 400)

        signup_count = _event_signup_count(event_id)
        if event["capacity"] < signup_count:
            return _event_form(
                event,
                {
                    "capacity": (
                        "Capacity can't be lower than the number of people "
                        "already signed up."
                    )
                },
                400,
            )

        connection = get_db()
        with connection.cursor() as cursor:
            cursor.execute(
                """
                UPDATE events
                SET title = %s, `date` = %s, location = %s,
                    capacity = %s, description = %s
                WHERE event_id = %s
                """,
                (
                    event["title"],
                    event["date"],
                    event["location"],
                    event["capacity"],
                    event["description"],
                    event_id,
                ),
            )
        connection.commit()
        return redirect(url_for("event_detail", event_id=event_id))

    @app.post("/events/<int:event_id>/delete")
    def event_delete(event_id):
        event = _get_event(event_id)
        if event is None:
            abort(404)

        if _event_signup_count(event_id):
            return (
                render_template(
                    "events/detail.html",
                    event=event,
                    error="Remove this event's signups first.",
                ),
                409,
            )

        connection = get_db()
        try:
            with connection.cursor() as cursor:
                cursor.execute(
                    "DELETE FROM events WHERE event_id = %s",
                    (event_id,),
                )
            connection.commit()
        except pymysql.err.IntegrityError as error:
            connection.rollback()
            if error.args and error.args[0] == 1451:
                return (
                    render_template(
                        "events/detail.html",
                        event=event,
                        error="Remove this event's signups first.",
                    ),
                    409,
                )
            raise

        return redirect(url_for("events"))
