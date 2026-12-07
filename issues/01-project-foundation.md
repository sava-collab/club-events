# Project Foundation and MySQL Configuration

## Description

Set up the small Flask application structure for the Collegiate Women in Business event sign-up app.

The implementation should use one route module rather than Flask blueprints, a small database connection/helper module, Jinja templates in `templates/`, environment variables for MySQL credentials, parameterized SQL, and Flask flash messages.

Add the base application entry point and ignore local secrets and virtual-environment files.

## Acceptance Criteria

- [ ] Flask starts successfully with a database configuration loaded from environment variables.
- [ ] A missing or invalid database configuration does not expose credentials or raw database errors.
- [ ] Database access is centralized in a small helper module.
- [ ] All SQL statements use parameterized values.
- [ ] The app uses one simple routes module for the initial implementation.
- [ ] Templates are stored in `templates/`.
- [ ] `.env` is ignored by Git.
- [ ] `.env.example` contains variable names with no real credentials.
- [ ] Plain HTML and minimal custom CSS are used; no frontend framework or Bootstrap is required.

## Dependencies

- None.
