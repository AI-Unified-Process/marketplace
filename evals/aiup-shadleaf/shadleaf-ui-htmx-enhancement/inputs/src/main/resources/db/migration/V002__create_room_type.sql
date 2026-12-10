CREATE SEQUENCE room_type_seq START WITH 1000 INCREMENT BY 1 CACHE 50;

CREATE TABLE room_type
(
    id       BIGINT DEFAULT nextval('room_type_seq') PRIMARY KEY,
    name     VARCHAR(50)    NOT NULL,
    capacity INTEGER        NOT NULL,
    price    DECIMAL(10, 2) NOT NULL,
    CONSTRAINT room_type_name_uk UNIQUE (name),
    CONSTRAINT room_type_capacity_ck CHECK (capacity BETWEEN 1 AND 10),
    CONSTRAINT room_type_price_ck CHECK (price >= 0)
);

-- Room types are maintained outside this application (entity model); these are the hotel's.
INSERT INTO room_type (id, name, capacity, price)
VALUES (1, 'Single', 1, 140.00),
       (2, 'Standard Double', 2, 190.00),
       (3, 'Deluxe Suite', 4, 420.00);
