# Rule-Focused Integration Tests

## Description

Add integration tests against a real test MySQL database for the rules most likely to cause incorrect application behavior.

Tests should reset the test database from `db/schema.sql` and `db/seed.sql` where feasible.

## Acceptance Criteria

- [ ] A test database can be reset from `db/schema.sql` and `db/seed.sql`.
- [ ] Tests reject duplicate signup pairs.
- [ ] Tests reject signups for full events.
- [ ] Tests reject signups for past events.
- [ ] Tests reject past-dated event creation and updates.
- [ ] Tests block deleting a member that has signups.
- [ ] Tests block deleting an event that has signups.
- [ ] Tests verify the duplicate signup constraint at the database level.
- [ ] Tests verify foreign-key restrictions where feasible.
- [ ] CRUD happy paths can be manually verified in the browser for the final demo.

## Dependencies

- Database Schema and Seed Data.
- Implement Member CRUD.
- Implement Event CRUD.
- Implement Signup CRUD.
- Validation and Error Handling.
