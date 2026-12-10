-- UC-030 Book Room: a registered guest to book for; the room types are the reference data of V002
INSERT INTO guest (id, first_name, last_name, email, date_of_birth)
VALUES (301, 'Noah', 'Frei', 'noah.frei@example.com', '1988-04-12')
ON CONFLICT (id) DO NOTHING;
