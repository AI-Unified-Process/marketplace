CREATE SEQUENCE reservation_seq START WITH 1000 INCREMENT BY 1 CACHE 50;

CREATE TABLE reservation
(
    id             BIGINT DEFAULT nextval('reservation_seq') PRIMARY KEY,
    version        INTEGER     NOT NULL DEFAULT 0,
    guest_id       BIGINT      NOT NULL REFERENCES guest (id),
    room_type_id   BIGINT      NOT NULL REFERENCES room_type (id),
    arrival_date   DATE        NOT NULL,
    departure_date DATE        NOT NULL,
    status         VARCHAR(20) NOT NULL,
    CONSTRAINT reservation_status_ck CHECK (status IN ('CONFIRMED', 'CHECKED_IN', 'CANCELLED')),
    -- UC-030 BR-001: The departure date of a reservation is after its arrival date.
    CONSTRAINT reservation_departure_after_arrival_ck CHECK (departure_date > arrival_date)
);

CREATE INDEX reservation_guest_ix ON reservation (guest_id);
CREATE INDEX reservation_room_type_ix ON reservation (room_type_id);
-- UC-031 (NFR-004): the arrivals of a period
CREATE INDEX reservation_arrival_ix ON reservation (arrival_date, status);
