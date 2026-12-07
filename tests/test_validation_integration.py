from datetime import date, timedelta

import pymysql
import pytest


def _signup_count(connection, member_id, event_id):
    with connection.cursor() as cursor:
        cursor.execute(
            """
            SELECT COUNT(*) AS signup_count
            FROM signups
            WHERE member_id = %s AND event_id = %s
            """,
            (member_id, event_id),
        )
        return cursor.fetchone()["signup_count"]


def test_duplicate_signup_is_rejected(client, mysql_connection):
    response = client.post(
        "/signups",
        data={"member_id": "1", "event_id": "1"},
    )

    assert response.status_code == 400
    assert b"This member is already signed up for this event." in response.data
    assert _signup_count(mysql_connection, 1, 1) == 1


def test_full_event_signup_is_rejected(client, mysql_connection):
    response = client.post(
        "/signups",
        data={"member_id": "3", "event_id": "1"},
    )

    assert response.status_code == 400
    assert b"This event is full." in response.data
    with mysql_connection.cursor() as cursor:
        cursor.execute(
            "SELECT COUNT(*) AS signup_count FROM signups WHERE event_id = %s",
            (1,),
        )
        assert cursor.fetchone()["signup_count"] == 2


def test_past_event_signup_is_rejected(client, mysql_connection):
    response = client.post(
        "/signups",
        data={"member_id": "1", "event_id": "3"},
    )

    assert response.status_code == 400
    assert b"This event has already passed." in response.data
    assert _signup_count(mysql_connection, 1, 3) == 0


def test_past_event_creation_is_rejected(client, mysql_connection):
    response = client.post(
        "/events",
        data={
            "title": "Past event test",
            "date": (date.today() - timedelta(days=30)).isoformat(),
            "location": "Test Hall",
            "capacity": "5",
        },
    )

    assert response.status_code == 400
    assert b"Event date can&#39;t be in the past." in response.data
    with mysql_connection.cursor() as cursor:
        cursor.execute(
            "SELECT event_id FROM events WHERE title = %s",
            ("Past event test",),
        )
        assert cursor.fetchone() is None


def test_changing_event_date_to_past_is_rejected(client, mysql_connection):
    with mysql_connection.cursor() as cursor:
        cursor.execute("SELECT `date` FROM events WHERE event_id = %s", (2,))
        original_date = cursor.fetchone()["date"]

    response = client.post(
        "/events/2/edit",
        data={
            "title": "Resume Workshop",
            "date": (date.today() - timedelta(days=30)).isoformat(),
            "location": "Student Center, Room 105",
            "capacity": "4",
            "description": "A practical workshop on preparing a business resume.",
        },
    )

    assert response.status_code == 400
    assert b"Event date can&#39;t be in the past." in response.data
    with mysql_connection.cursor() as cursor:
        cursor.execute("SELECT `date` FROM events WHERE event_id = %s", (2,))
        assert cursor.fetchone()["date"] == original_date


def test_unchanged_past_event_date_can_be_edited(client, mysql_connection):
    with mysql_connection.cursor() as cursor:
        cursor.execute("SELECT `date` FROM events WHERE event_id = %s", (3,))
        past_date = cursor.fetchone()["date"]

    response = client.post(
        "/events/3/edit",
        data={
            "title": "Updated alumni social",
            "date": past_date.isoformat(),
            "location": "Updated Alumni House",
            "capacity": "10",
            "description": "Updated event details.",
        },
    )

    assert response.status_code == 302
    assert response.headers["Location"].endswith("/events/3")
    with mysql_connection.cursor() as cursor:
        cursor.execute("SELECT title FROM events WHERE event_id = %s", (3,))
        assert cursor.fetchone()["title"] == "Updated alumni social"


def test_member_delete_with_signups_is_blocked(client, mysql_connection):
    response = client.post("/members/1/delete")

    assert response.status_code == 409
    assert b"Remove this member&#39;s signups first." in response.data
    with mysql_connection.cursor() as cursor:
        cursor.execute("SELECT member_id FROM members WHERE member_id = %s", (1,))
        assert cursor.fetchone() is not None


def test_event_delete_with_signups_is_blocked(client, mysql_connection):
    response = client.post("/events/1/delete")

    assert response.status_code == 409
    assert b"Remove this event&#39;s signups first." in response.data
    with mysql_connection.cursor() as cursor:
        cursor.execute("SELECT event_id FROM events WHERE event_id = %s", (1,))
        assert cursor.fetchone() is not None


def test_signup_pair_unique_constraint_is_enforced_by_mysql(mysql_connection):
    with pytest.raises(pymysql.err.IntegrityError) as error:
        with mysql_connection.cursor() as cursor:
            cursor.execute(
                "INSERT INTO signups (member_id, event_id) VALUES (%s, %s)",
                (1, 1),
            )
    mysql_connection.rollback()

    assert error.value.args[0] == 1062


@pytest.mark.parametrize(
    ("statement", "parameters"),
    [
        ("DELETE FROM members WHERE member_id = %s", (1,)),
        ("DELETE FROM events WHERE event_id = %s", (1,)),
        (
            "INSERT INTO signups (member_id, event_id) VALUES (%s, %s)",
            (999999, 1),
        ),
        (
            "INSERT INTO signups (member_id, event_id) VALUES (%s, %s)",
            (1, 999999),
        ),
    ],
)
def test_foreign_key_restrictions_are_enforced_by_mysql(
    mysql_connection, statement, parameters
):
    with pytest.raises(pymysql.err.IntegrityError) as error:
        with mysql_connection.cursor() as cursor:
            cursor.execute(statement, parameters)
    mysql_connection.rollback()

    assert error.value.args[0] in (1451, 1452)
