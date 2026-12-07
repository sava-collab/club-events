INSERT INTO members (member_id, name, email, class_year, major)
VALUES
    (1, 'Riley Chen', 'riley.chen@example.test', 2027, 'Marketing'),
    (2, 'Jordan Patel', 'jordan.patel@example.test', 2028, 'Finance'),
    (3, 'Morgan Brooks', 'morgan.brooks@example.test', 2026, NULL),
    (4, 'Taylor Rivera', 'taylor.rivera@example.test', 2029, 'Management')
ON DUPLICATE KEY UPDATE
    name = VALUES(name),
    email = VALUES(email),
    class_year = VALUES(class_year),
    major = VALUES(major);

INSERT INTO events (event_id, title, `date`, location, capacity, description)
VALUES
    (
        1,
        'Women in Business Career Panel',
        DATE_ADD(CURRENT_DATE, INTERVAL 14 DAY),
        'Business Hall, Room 210',
        2,
        'A panel discussion with women working in business.'
    ),
    (
        2,
        'Resume Workshop',
        DATE_ADD(CURRENT_DATE, INTERVAL 21 DAY),
        'Student Center, Room 105',
        4,
        'A practical workshop on preparing a business resume.'
    ),
    (
        3,
        'Alumni Networking Social',
        DATE_SUB(CURRENT_DATE, INTERVAL 30 DAY),
        'Alumni House',
        10,
        'A networking event with club alumni.'
    )
ON DUPLICATE KEY UPDATE
    title = VALUES(title),
    `date` = VALUES(`date`),
    location = VALUES(location),
    capacity = VALUES(capacity),
    description = VALUES(description);

INSERT INTO signups (signup_id, member_id, event_id)
VALUES
    (1, 1, 1),
    (2, 2, 1),
    (3, 3, 2),
    (4, 4, 3)
ON DUPLICATE KEY UPDATE
    member_id = VALUES(member_id),
    event_id = VALUES(event_id);
