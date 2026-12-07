# Database Schema and Seed Data

## Description

Create the MySQL database deliverables in `db/schema.sql` and `db/seed.sql`.

The schema must use InnoDB tables for `members`, `events`, and `signups`, with an auto-increment surrogate `signup_id`, foreign keys, and a unique constraint on `(member_id, event_id)`.

Both member and event deletes must be restricted when related signups exist. Seed data must cover representative members, upcoming events, past events, and valid signups.

## Acceptance Criteria

- [ ] `db/schema.sql` creates `members`, `events`, and `signups`.
- [ ] All primary and foreign keys are defined correctly.
- [ ] `signups.member_id` references `members.member_id` with `ON DELETE RESTRICT`.
- [ ] `signups.event_id` references `events.event_id` with `ON DELETE RESTRICT`.
- [ ] `signups` has `UNIQUE(member_id, event_id)`.
- [ ] Member email addresses are unique.
- [ ] `class_year` is a required integer (2020–2035) and `major` is nullable.
- [ ] Event capacity is stored as a positive whole number.
- [ ] `db/seed.sql` inserts several members and representative upcoming and past events.
- [ ] `db/seed.sql` includes at least one event that is already full, so the capacity rule can be demonstrated.
- [ ] Seed signups do not contain duplicate member/event pairs.
- [ ] Running schema and seed scripts against a fresh test database produces a usable database.

## Dependencies

- Project Foundation and MySQL Configuration.
