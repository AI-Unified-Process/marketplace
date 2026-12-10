-- UC-020 Register Guest: a guest whose email is already registered (A1)
INSERT INTO guest (id, first_name, last_name, email, date_of_birth)
VALUES (201, 'Sophie', 'Imhof', 'registered@example.com', '1980-02-29')
ON CONFLICT (id) DO NOTHING;
