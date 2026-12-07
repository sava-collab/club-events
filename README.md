Video walkthrough: [Add video link here](VIDEO_URL)

# Collegiate Women in Business Club Events

A Flask application for managing club members, events, and event signups with MySQL.

## Requirements

- Python 3.10 or newer
- MySQL 8.0.16 or newer (for enforced `CHECK` constraints)

## Local setup

Run these commands from the repository root.

### 1. Create and activate a virtual environment

macOS/Linux:

```sh
python3 -m venv venv
source venv/bin/activate
```

Windows PowerShell:

```powershell
py -m venv venv
venv\Scripts\Activate.ps1
```

Install the project dependencies:

```sh
pip install -r requirements.txt
```

### 2. Create the MySQL databases

Connect to MySQL with an administrator account:

```sh
mysql -u root -p
```

Create one database for the app and a separate, disposable database for tests:

```sql
CREATE DATABASE club_events
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

CREATE DATABASE club_events_test
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;
```

The MySQL account used by the app and tests must have access to both databases.
The test account also needs permission to drop and create tables in
`club_events_test`, because the integration tests rebuild its tables.

### 3. Configure environment variables

Copy `.env.example` to `.env`:

```sh
cp .env.example .env
```

On Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

Set the variables in `.env` for your local MySQL installation:

```dotenv
DB_HOST=localhost
DB_USER=your_mysql_user
DB_PASSWORD=your_mysql_password
DB_NAME=club_events
TEST_DB_NAME=club_events_test
SECRET_KEY=replace_with_a_random_secret
```

`DB_NAME` is the application database. `TEST_DB_NAME` must be a different,
dedicated database; never point it at `DB_NAME` or `club_events`. The test
fixture refuses those names and resets the test database before every test.
Keep real credentials in `.env`, not in source control.

### 4. Load the schema and seed data

From the repository root, load both SQL files into the application database.
Replace the host, user, and database in these examples to match `.env`; `-p`
prompts for the MySQL password.

```sh
mysql -h localhost -u your_mysql_user -p club_events < db/schema.sql
mysql -h localhost -u your_mysql_user -p club_events < db/seed.sql
```

The seed adds sample members, upcoming and past events, and signups. The
integration test fixture loads the same schema and seed into `TEST_DB_NAME`
automatically.

### 5. Run the application

With the virtual environment active:

```sh
flask --app app run
```

Open <http://127.0.0.1:5000> in a browser.

### 6. Run the integration tests

Ensure `TEST_DB_NAME` exists and is separate from the application database,
then run from the repository root:

```sh
pytest -v
```

These are real-MySQL integration tests, not mocked database tests. Before each
test, the fixture drops and recreates the tables in `TEST_DB_NAME` from
`db/schema.sql` and `db/seed.sql`. Use only a disposable test database here;
the test suite must never be pointed at data you need to keep.

## Manual verification

Use the navigation to move between **Members**, **Events**, and **Signups**.
Check that list pages, detail pages, and forms are readable and that navigation
is present throughout the app.

### Members

1. Open the member list, view a member, and create and edit a member.
2. Submit a form with a required field blank and verify a field-level message.
   Try an email without `@` and verify `Enter a valid email address.` Try an
   email already in use and verify `That email is already registered.`
3. Try a class year outside 2020–2035 and verify
   `Class year must be a 4-digit integer from 2020 to 2035.`
4. Try deleting a member with a signup. The delete must be blocked with
   `Remove this member's signups first.` Delete the signup first, then retry
   the member deletion if desired.

### Events

1. Open the event list and detail pages. Verify event details show the signup
   count and remaining capacity. Create and edit an upcoming event.
2. Try creating an event with a past date and changing an event date to the
   past; both should show `Event date can't be in the past.` Editing other
   fields of an already-past event while keeping its date unchanged is allowed.
3. Try setting capacity below the current signup count and verify
   `Capacity can't be lower than the number of people already signed up.`
4. Try deleting an event with signups. The delete must be blocked with
   `Remove this event's signups first.` Delete its signups first, then retry
   the event deletion if desired.

### Signups

1. Create a signup for a member and an upcoming event, then view, edit, and
   delete it.
2. Try adding the same member to the same event twice and verify
   `This member is already signed up for this event.`
3. Try signing up for a full event and for a past event. Verify the messages
   `This event is full.` and `This event has already passed.`
4. Verify that historical signups remain visible and can still be managed
   after their event date has passed.

Delete actions are submitted as forms; restricted-delete errors should remain
visible on the page. Validation failures should preserve the submitted form
values and show clear messages.
