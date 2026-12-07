# Implement Event CRUD

## Description

Implement full create, read, update, and delete operations for club events.

Event fields are `event_id`, `title`, `date`, `location`, `capacity`, and `description`. Event forms must prevent past dates and invalid capacities.

Event details should show the current signup count and remaining capacity.

## Acceptance Criteria

- [ ] The app lists all events.
- [ ] The app provides create, detail, edit, and delete flows.
- [ ] Required event fields show `<Field> is required.`
- [ ] Capacity must be a positive whole number and otherwise shows `Capacity must be a positive whole number.`
- [ ] Creating an event with a past date, or changing an event's date to a past date, shows `Event date can't be in the past.` Editing other fields of a past event (without changing the date) is allowed.
- [ ] Lowering capacity below the current signup count shows `Capacity can't be lower than the number of people already signed up.`
- [ ] Event details show the current signup count and remaining capacity.
- [ ] Deleting an event with signups shows `Remove this event's signups first.`
- [ ] Event routes use parameterized SQL and handle missing records with a clear 404 page.

## Dependencies

- Project Foundation and MySQL Configuration.
- Database Schema and Seed Data.
