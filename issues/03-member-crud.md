# Implement Member CRUD

## Description

Implement full create, read, update, and delete operations for club members.

Member fields are `member_id`, `name`, `email`, `class_year`, and `major`. Required fields and unique email validation must produce clear errors.

Deleting a member must be rejected when signup rows reference that member.

## Acceptance Criteria

- [ ] The app lists all members.
- [ ] The app provides create, detail, edit, and delete flows.
- [ ] `name`, `email`, and `class_year` are required.
- [ ] Blank required fields show `<Field> is required.`
- [ ] Email addresses without `@` show `Enter a valid email address.`
- [ ] Duplicate email addresses show `That email is already registered.`
- [ ] A valid `class_year` is a 4-digit integer from 2020 through 2035.
- [ ] `major` is optional.
- [ ] Deleting a member with signups shows `Remove this member's signups first.`
- [ ] Member routes use parameterized SQL and handle missing records with a clear 404 page.

## Dependencies

- Project Foundation and MySQL Configuration.
- Database Schema and Seed Data.
