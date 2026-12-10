-- UC-031 Search Reservations: arrivals in March 2030, on the boundaries of the period 2030-03-01 to 2030-03-07, two
-- on the same day (sorted by last name), one outside on each side, and a cancelled one inside (BR-001)
INSERT INTO guest (id, first_name, last_name, email, date_of_birth)
VALUES (311, 'Elena', 'Amsler', 'elena.amsler@example.com', '1983-06-21'),
       (312, 'Jonas', 'Zimmermann', 'jonas.zimmermann@example.com', '1979-12-03'),
       (313, 'Lara', 'Keller', 'lara.keller@example.com', '1995-09-17')
ON CONFLICT (id) DO NOTHING;

INSERT INTO reservation (id, version, guest_id, room_type_id, arrival_date, departure_date, status)
VALUES (3101, 0, 312, 2, '2030-03-01', '2030-03-03', 'CONFIRMED'),
       (3102, 0, 311, 3, '2030-03-01', '2030-03-05', 'CHECKED_IN'),
       (3103, 0, 313, 1, '2030-03-05', '2030-03-06', 'CANCELLED'),
       (3104, 0, 313, 1, '2030-03-07', '2030-03-09', 'CONFIRMED'),
       (3105, 0, 311, 1, '2030-03-08', '2030-03-10', 'CONFIRMED'),
       (3106, 0, 312, 2, '2030-02-28', '2030-03-01', 'CONFIRMED')
ON CONFLICT (id) DO NOTHING;
