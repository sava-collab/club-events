# Validation and Error Handling

## Description

Complete application-level validation and safe error handling across member, event, and signup routes.

Validation must happen in Flask before inserts and updates, with MySQL constraints providing a second line of defense. User-facing validation must not expose SQL details.

## Acceptance Criteria

- [ ] Required member and event fields are checked in route handlers.
- [ ] Member, event, and signup foreign-key relationships are verified before writes.
- [ ] Duplicate signups are caught by application validation and translated if the database constraint is reached.
- [ ] The app has clear handling for invalid and missing IDs.
- [ ] Database and unexpected errors use a clear 500 page and server-side logging.
- [ ] Raw SQL exceptions are never displayed to users.
- [ ] Flask flash messages or field-level errors make validation failures clear.
- [ ] Restricted deletes are blocked and return clear user-facing messages.

## Dependencies

- Implement Member CRUD.
- Implement Event CRUD.
- Implement Signup CRUD.
