# Product Requirements Document

## 1. Product Summary

Build a small Flask and MySQL web application for Collegiate Women in Business officers to manage members, events, and event signups.

The application is an officer-facing CRUD tool. It does not include authentication or public member accounts.

## 2. Goals

- Manage members with full create, read, update, and delete operations.
- Manage events with full create, read, update, and delete operations.
- Manage signups with full create, read, update, and delete operations.
- Prevent duplicate signups and invalid signup relationships.
- Enforce event capacity and date rules with clear user-facing errors.
- Provide a complete MySQL schema and repeatable seed data.

## 3. Non-goals

- Login or account authentication.
- Member-facing self-registration.
- Role or permission management.
- Waitlists.
- Notifications or email.
- REST/API versioning.
- Migrations framework.
- ORM or frontend framework.
- Deployment configuration.
- Concurrency locking for capacity checks.

## 4. User

The primary user is a club officer. The officer can view and maintain all members, events, and signups.

## 5. Data Model

### 5.1 `members`

Fields:

- `member_id`: integer primary key, auto-increment.
- `name`: required text.
- `email`: required, unique text.
- `class_year`: required 4-digit integer between 2020 and 2035.
- `major`: optional text.

All required member fields must produce clear validation errors.

### 5.2 `events`

Fields:

- `event_id`: integer primary key, auto-increment.
- `title`: required text.
- `date`: required date.
- `location`: required text.
- `capacity`: required integer greater than zero.
- `description`: optional text.

An officer cannot create or edit an event to a past date.

### 5.3 `signups`

Fields:

- `signup_id`: integer primary key, auto-increment.
- `member_id`: required foreign key referencing `members.member_id`.
- `event_id`: required foreign key referencing `events.event_id`.

The combination `(member_id, event_id)` must have a database `UNIQUE` constraint in addition to the surrogate primary key.

### 5.4 Referential Integrity

- `signups.member_id` uses `ON DELETE RESTRICT`.
- `signups.event_id` uses `ON DELETE RESTRICT`.
- The UI must block deleting a member or event that has signups.
- The UI must display clear errors such as:
  - `Remove this member's signups first.`
  - `Remove this event's signups first.`

## 6. Functional Requirements

### 6.1 Members

- List all members.
- Display a create-member form.
- Create a member after validation.
- Display member details.
- Display an edit-member form.
- Update a member after validation.
- Delete a member.
- Reject blank required fields with: `<Field> is required.`
- Reject an email without "@" with: `Enter a valid email address.`
- Reject duplicate email addresses with: `That email is already registered.`
- If signups exist, reject deletion rather than cascading or setting foreign keys to null.

### 6.2 Events

- List all events.
- Display a create-event form.
- Create an event after validation.
- Display event details, including current signup count and remaining capacity.
- Display an edit-event form.
- Update an event after validation.
- Delete an event.
- Reject blank required fields with: `<Field> is required.`
- Reject capacities that are not positive integers with: `Capacity must be a positive whole number.`
- Reject past dates on event create, and on update only when the date is changed, with: `Event date can't be in the past.`
- Reject lowering an event's capacity below its current number of signups with: `Capacity can't be lower than the number of people already signed up.`
- If signups exist, reject deletion.

### 6.3 Signups

- List all signups.
- Display member and event names rather than exposing only foreign-key IDs.
- Display a create-signup form with member and event selections.
- Create a signup after validation.
- Display an edit-signup form.
- Update a signup after validation.
- Delete a signup.
- Require a valid member and event.
- Reject a duplicate `(member_id, event_id)` combination with:
  `This member is already signed up for this event.`
- Reject a signup for a past event.
- Reject a signup if the event is already at capacity with:
  `This event is full.`
- Existing historical signups remain viewable and editable/deletable even if the event date later becomes past.

### 6.4 Capacity

The event's capacity is stored only in `events.capacity`.

The signup create/edit flow must count current signups for the event and compare that count with the event capacity.

When editing an existing signup, the capacity count and the duplicate check must exclude the signup being edited, so re-saving a signup on a full event is not rejected.

For this small officer-run scope, capacity validation may use a check-then-insert implementation. A concurrent check-insert race is acknowledged as a known limitation and does not require locking.

## 7. Validation and Error Handling

- Validation must occur in Flask route handlers.
- Validation must also be enforced by MySQL constraints where applicable.
- Required fields must have clear field-level or flash errors.
- SQL exceptions must not be shown to the user.
- Duplicate signups must be caught or translated into a clear message.
- Invalid foreign keys must be translated into clear messages.
- The app should provide clear 404 handling for missing records.
- Database or unexpected errors should use a simple clear 500 page and server-side logging.

## 8. Routes

Keep application routes in one simple routes module. A separate blueprint module is not required.

Minimum route coverage:

- `GET /members`
- `GET /members/new`
- `POST /members`
- `GET /members/<member_id>`
- `GET /members/<member_id>/edit`
- `POST /members/<member_id>/edit`
- `POST /members/<member_id>/delete`
- `GET /events`
- `GET /events/new`
- `POST /events`
- `GET /events/<event_id>`
- `GET /events/<event_id>/edit`
- `POST /events/<event_id>/edit`
- `POST /events/<event_id>/delete`
- `GET /signups`
- `GET /signups/new`
- `POST /signups`
- `GET /signups/<signup_id>/edit`
- `POST /signups/<signup_id>/edit`
- `POST /signups/<signup_id>/delete`

Implementation may consolidate GET and POST form handling on the same route if route behavior remains clear.

## 9. Technical Requirements

- Python Flask.
- PyMySQL or an equivalent direct MySQL client.
- MySQL InnoDB tables.
- Parameterized SQL for every user-derived value.
- Environment variables for database credentials.
- A small database connection/helper module.
- Jinja templates stored in `templates/`.
- Flask flash messages for validation feedback.
- Plain HTML templates with minimal custom CSS; no Bootstrap or frontend framework.

## 10. Configuration

Database credentials must be loaded from environment variables.

The repository must include:

- `.env.example` with variable names and no real credentials.
- `.env` ignored through `.gitignore`.
- `db/schema.sql`.
- `db/seed.sql`.
- Setup instructions in `README.md`.

The README must explain database creation, environment setup, schema loading, seed loading, and application startup.

## 11. Database Deliverables

### `db/schema.sql`

Must create:

- The three tables.
- Primary keys.
- Foreign keys.
- The `signups` unique constraint.
- Appropriate required and positive-value constraints.
- InnoDB table definitions.

### `db/seed.sql`

Must provide representative data for:

- Several members.
- Upcoming and past events.
- A mix of valid signups.
- Enough event capacity examples to demonstrate validation behavior.

## 12. Testing Requirements

Automated integration tests must use a real test MySQL database when feasible.

Tests must cover:

- Duplicate signup rejection.
- Full-event rejection.
- Past-event signup rejection.
- Past-date event rejection.
- Member deletion blocked when signups exist.
- Event deletion blocked when signups exist.

The test database should be reset from `db/schema.sql` and `db/seed.sql`.

Basic CRUD for each entity may be verified manually in the browser for the demo.

Manual verification must cover:

- Visual layout.
- Navigation.
- Form validation messages.
- Creating, viewing, editing, and deleting each entity.
- Browsing historical signups.
- Browser behavior for restricted deletes.

## 13. Acceptance Criteria

The application is complete when:

1. An officer can perform CRUD for members, events, and signups.
2. The database contains the required foreign keys and duplicate-signup constraint.
3. Deleting a member or event with signups is blocked.
4. Duplicate, full, and past-event signups are rejected with clear messages.
5. Past event dates are rejected in event forms.
6. Existing signups remain intact and visible as history.
7. SQL is parameterized and database credentials are not committed.
8. `db/schema.sql` and `db/seed.sql` can reset a usable database.
9. `.env.example` and README setup instructions allow a grader to configure the app.
10. Automated tests cover the listed rule-focused cases.
