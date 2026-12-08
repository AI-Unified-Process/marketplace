CREATE SEQUENCE guest_seq START WITH 1000 INCREMENT BY 1 CACHE 50;

CREATE TABLE guest
(
    id            BIGINT DEFAULT nextval('guest_seq') PRIMARY KEY,
    first_name    VARCHAR(100) NOT NULL,
    last_name     VARCHAR(100) NOT NULL,
    email         VARCHAR(255) NOT NULL,
    date_of_birth DATE         NOT NULL,
    -- UC-020 BR-001: No two guest records may share the same email address.
    CONSTRAINT guest_email_uk UNIQUE (email)
);

-- UC-021: the search by the start of the last name, regardless of case
CREATE INDEX guest_last_name_upper_ix ON guest (upper(last_name) varchar_pattern_ops);
