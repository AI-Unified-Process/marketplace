-- UC-021 Find Guest: last names that start alike, in mixed case (BR-001), and one that does not
INSERT INTO guest (id, first_name, last_name, email, date_of_birth)
VALUES (211, 'Anna', 'Berger', 'anna.berger@example.com', '1985-03-14'),
       (212, 'Bruno', 'Bernasconi', 'bruno.bernasconi@example.com', '1972-08-30'),
       (213, 'Luca', 'Rossi', 'luca.rossi@example.com', '1990-07-02'),
       (214, 'Mia', 'Weber', 'mia.weber@example.com', '1978-11-23'),
       (215, 'Ida', 'van Bergen', 'ida.vanbergen@example.com', '1969-01-05')
ON CONFLICT (id) DO NOTHING;
