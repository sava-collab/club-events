# Implement Signup CRUD

## Description

Implement full create, read, update, and delete operations for signups.

A signup connects one member to one event and uses a surrogate `signup_id` plus a database unique constraint on `(member_id, event_id)`. Lists and details should display member and event names.

## Acceptance Criteria

- [ ] The app lists all signups with member and event names.
- [ ] The app provides create, edit, and delete flows.
- [ ] Creating or editing a signup requires valid member and event selections.
- [ ] Duplicate `(member_id, event_id)` pairs show `This member is already signed up for this event.`
- [ ] Signups for past events are rejected.
- [ ] Signups for full events show `This event is full.`
- [ ] Capacity uses a simple check-then-insert with no row locking; the concurrent last-seat race is a documented known limitation.
- [ ] Editing an existing signup excludes that signup from duplicate and capacity counts.
- [ ] Existing signups remain viewable and editable/deletable after their event date becomes past.
- [ ] Signup routes use parameterized SQL and handle missing records with a clear 404 page.

## Dependencies

- Project Foundation and MySQL Configuration.
- Database Schema and Seed Data.
- Implement Member CRUD.
- Implement Event CRUD.
