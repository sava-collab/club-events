CREATE TABLE IF NOT EXISTS members (
    member_id INT NOT NULL AUTO_INCREMENT,
    name VARCHAR(255) NOT NULL,
    email VARCHAR(254) NOT NULL,
    class_year INT NOT NULL,
    major VARCHAR(255) NULL,
    PRIMARY KEY (member_id),
    CONSTRAINT uq_members_email UNIQUE (email),
    CONSTRAINT chk_members_class_year CHECK (class_year BETWEEN 2020 AND 2035)
) ENGINE=InnoDB
  DEFAULT CHARACTER SET=utf8mb4
  COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS events (
    event_id INT NOT NULL AUTO_INCREMENT,
    title VARCHAR(255) NOT NULL,
    `date` DATE NOT NULL,
    location VARCHAR(255) NOT NULL,
    capacity INT NOT NULL,
    description TEXT NULL,
    PRIMARY KEY (event_id),
    CONSTRAINT chk_events_capacity CHECK (capacity > 0)
) ENGINE=InnoDB
  DEFAULT CHARACTER SET=utf8mb4
  COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS signups (
    signup_id INT NOT NULL AUTO_INCREMENT,
    member_id INT NOT NULL,
    event_id INT NOT NULL,
    PRIMARY KEY (signup_id),
    CONSTRAINT uq_signups_member_event UNIQUE (member_id, event_id),
    CONSTRAINT fk_signups_member
        FOREIGN KEY (member_id)
        REFERENCES members (member_id)
        ON DELETE RESTRICT,
    CONSTRAINT fk_signups_event
        FOREIGN KEY (event_id)
        REFERENCES events (event_id)
        ON DELETE RESTRICT
) ENGINE=InnoDB
  DEFAULT CHARACTER SET=utf8mb4
  COLLATE=utf8mb4_unicode_ci;
