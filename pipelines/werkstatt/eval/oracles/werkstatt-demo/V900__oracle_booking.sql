-- Oracle of the Werkstatt eval (selfcheck.py only): the smallest schema the UC-002 specification needs.
create table oracle_booking (
    id        bigint generated always as identity primary key,
    room_id   bigint       not null references room (id),
    booked_by varchar(100) not null,
    starts_at timestamp    not null,
    ends_at   timestamp    not null,
    purpose   varchar(200)
);
