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
        elif field in ("title", "location") and len(event[field]) > 255:
            errors[field] = f"{label} must be 255 characters or fewer."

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


def _signup_from_form():
    signup = {
        "member_id": request.form.get("member_id", "").strip(),
        "event_id": request.form.get("event_id", "").strip(),
    }
    errors = {}

    for field, label in (("member_id", "Member"), ("event_id", "Event")):
        value = signup[field]
        if not value:
            errors[field] = f"{label} is required."
        elif not (
            value.isascii()
            and value.isdigit()
            and len(value) <= 10
            and 0 < int(value) <= 2147483647
        ):
            errors[field] = f"Select a valid {label.lower()}."
        else:
            signup[field] = int(value)

    return signup, errors


def _get_signup(signup_id):
    with get_db().cursor() as cursor:
        cursor.execute(
            """
            SELECT
                s.signup_id,
                s.member_id,
                s.event_id,
                m.name AS member_name,
                e.title AS event_title,
                e.`date` AS event_date
            FROM signups AS s
            JOIN members AS m ON m.member_id = s.member_id
            JOIN events AS e ON e.event_id = s.event_id
            WHERE s.signup_id = %s
            """,
            (signup_id,),
        )
        return cursor.fetchone()


def _signup_exists(member_id, event_id, exclude_signup_id=None):
    query = """
        SELECT signup_id
        FROM signups
        WHERE member_id = %s AND event_id = %s
    """
    parameters = (member_id, event_id)
    if exclude_signup_id is not None:
        query += " AND signup_id <> %s"
        parameters += (exclude_signup_id,)

    with get_db().cursor() as cursor:
        cursor.execute(query + " LIMIT 1", parameters)
        return cursor.fetchone() is not None


def _validate_signup(signup, existing_signup=None):
    errors = {}

    with get_db().cursor() as cursor:
        cursor.execute(
            "SELECT member_id FROM members WHERE member_id = %s",
            (signup["member_id"],),
        )
        member_exists = cursor.fetchone() is not None
    if not member_exists:
        errors["member_id"] = "Select a valid member."

    event = _get_event(signup["event_id"])
    if event is None:
        errors["event_id"] = "Select a valid event."

    if errors:
        return errors

    existing_signup_id = existing_signup["signup_id"] if existing_signup else None
    if _signup_exists(
        signup["member_id"],
        signup["event_id"],
        exclude_signup_id=existing_signup_id,
    ):
        errors["event_id"] = "This member is already signed up for this event."
        return errors

    existing_event_id = existing_signup["event_id"] if existing_signup else None
    if event["date"] < date.today() and event["event_id"] != existing_event_id:
        errors["event_id"] = "This event has already passed."
        return errors

    signup_count = _event_signup_count(signup["event_id"])
    if existing_signup_id is not None:
        signup_count -= 1 if existing_signup["event_id"] == signup["event_id"] else 0

    # This check intentionally does not lock the event; simultaneous signups can race.
    if signup_count >= event["capacity"]:
        errors["event_id"] = "This event is full."

    return errors


def _signup_form(signup, errors=None, status=200):
    with get_db().cursor() as cursor:
        cursor.execute(
            "SELECT member_id, name FROM members ORDER BY name, member_id"
        )
        members = cursor.fetchall()
        cursor.execute(
            "SELECT event_id, title, `date` FROM events ORDER BY `date`, event_id"
        )
        events = cursor.fetchall()

    return (
        render_template(
            "signups/form.html",
            signup=signup,
            members=members,
            events=events,
            errors=errors or {},
            today=date.today(),
        ),
        status,
    )


def _signup_write_error(error):
    if error.args and error.args[0] == 1062:
        return {"event_id": "This member is already signed up for this event."}
    if error.args and error.args[0] == 1452:
        return {"event_id": "Selected member or event no longer exists."}
    raise error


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

    @app.errorhandler(500)
    def internal_server_error(_error):
        return render_template("500.html"), 500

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

    @app.get("/signups")
    def signups():
        with get_db().cursor() as cursor:
            cursor.execute(
                """
                SELECT
                    s.signup_id,
                    s.member_id,
                    s.event_id,
                    m.name AS member_name,
                    e.title AS event_title,
                    e.`date` AS event_date
                FROM signups AS s
                JOIN members AS m ON m.member_id = s.member_id
                JOIN events AS e ON e.event_id = s.event_id
                ORDER BY e.`date`, e.title, m.name, s.signup_id
                """
            )
            signup_rows = cursor.fetchall()
        return render_template("signups/list.html", signups=signup_rows)

    @app.get("/signups/new")
    def signup_new():
        return _signup_form({"member_id": "", "event_id": ""})

    @app.post("/signups")
    def signup_create():
        signup, errors = _signup_from_form()
        if not errors:
            errors = _validate_signup(signup)
        if errors:
            return _signup_form(signup, errors, 400)

        connection = get_db()
        try:
            with connection.cursor() as cursor:
                cursor.execute(
                    """
                    INSERT INTO signups (member_id, event_id)
                    VALUES (%s, %s)
                    """,
                    (signup["member_id"], signup["event_id"]),
                )
                signup_id = cursor.lastrowid
            connection.commit()
        except pymysql.err.IntegrityError as error:
            connection.rollback()
            return _signup_form(
                signup,
                _signup_write_error(error),
                400,
            )

        return redirect(url_for("signup_detail", signup_id=signup_id))

    @app.get("/signups/<int:signup_id>")
    def signup_detail(signup_id):
        signup = _get_signup(signup_id)
        if signup is None:
            abort(404)
        return render_template("signups/detail.html", signup=signup)

    @app.get("/signups/<int:signup_id>/edit")
    def signup_edit(signup_id):
        signup = _get_signup(signup_id)
        if signup is None:
            abort(404)
        return _signup_form(signup)

    @app.post("/signups/<int:signup_id>/edit")
    def signup_update(signup_id):
        existing_signup = _get_signup(signup_id)
        if existing_signup is None:
            abort(404)

        signup, errors = _signup_from_form()
        signup["signup_id"] = signup_id
        if not errors:
            errors = _validate_signup(signup, existing_signup)
        if errors:
            return _signup_form(signup, errors, 400)

        connection = get_db()
        try:
            with connection.cursor() as cursor:
                cursor.execute(
                    """
                    UPDATE signups
                    SET member_id = %s, event_id = %s
                    WHERE signup_id = %s
                    """,
                    (signup["member_id"], signup["event_id"], signup_id),
                )
            connection.commit()
        except pymysql.err.IntegrityError as error:
            connection.rollback()
            return _signup_form(
                signup,
                _signup_write_error(error),
                400,
            )

        return redirect(url_for("signup_detail", signup_id=signup_id))

    @app.post("/signups/<int:signup_id>/delete")
    def signup_delete(signup_id):
        if _get_signup(signup_id) is None:
            abort(404)

        connection = get_db()
        with connection.cursor() as cursor:
            cursor.execute(
                "DELETE FROM signups WHERE signup_id = %s",
                (signup_id,),
            )
        connection.commit()
        return redirect(url_for("signups"))
