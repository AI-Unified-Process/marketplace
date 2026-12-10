# Entity Model

## Entity Relationship Diagram

```mermaid
erDiagram
    GUEST ||--o{ RESERVATION : "books"
    ROOM_TYPE ||--o{ RESERVATION : "is reserved as"
```

### GUEST

A person registered at the front desk who can be assigned to a reservation.

| Attribute     | Description                | Data Type | Length/Precision | Validation Rules                |
|---------------|----------------------------|-----------|------------------|---------------------------------|
| id            | Unique identifier          | Long      | 19               | Primary Key, Sequence           |
| first_name    | First name of the guest    | String    | 100              | Not Null                        |
| last_name     | Last name of the guest     | String    | 100              | Not Null                        |
| email         | Email address of the guest | String    | 255              | Not Null, Unique, Format: Email |
| date_of_birth | Date of birth of the guest | Date      | -                | Not Null                        |

### ROOM_TYPE

A category of rooms with shared capacity and price. Room types are maintained outside this application.

| Attribute | Description          | Data Type | Length/Precision | Validation Rules          |
|-----------|----------------------|-----------|------------------|---------------------------|
| id        | Unique identifier    | Long      | 19               | Primary Key, Sequence     |
| name      | Room type name       | String    | 50               | Not Null, Unique          |
| capacity  | Guest capacity       | Integer   | 10               | Not Null, Min: 1, Max: 10 |
| price     | Nightly price in CHF | Decimal   | 10,2             | Not Null, Min: 0          |

### RESERVATION

A guest's booking of a room type for a stay.

| Attribute      | Description                    | Data Type | Length/Precision | Validation Rules                                   |
|----------------|--------------------------------|-----------|------------------|----------------------------------------------------|
| id             | Unique identifier              | Long      | 19               | Primary Key, Sequence                              |
| version        | Version for optimistic locking | Integer   | 10               | Not Null                                           |
| guest_id       | The guest who booked           | Long      | 19               | Not Null, Foreign Key (GUEST.id)                   |
| room_type_id   | The reserved room type         | Long      | 19               | Not Null, Foreign Key (ROOM_TYPE.id)               |
| arrival_date   | First night                    | Date      | -                | Not Null                                           |
| departure_date | Day of departure               | Date      | -                | Not Null                                           |
| status         | State of the reservation       | String    | 20               | Not Null, Values: CONFIRMED, CHECKED_IN, CANCELLED |

#### Constraints

- The departure date must be after the arrival date.
