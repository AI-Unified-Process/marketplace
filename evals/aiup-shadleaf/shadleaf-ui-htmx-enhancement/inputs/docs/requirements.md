# Requirements

## Functional Requirements

| ID     | Title             | User Story                                                                                                   | Priority | Status      |
|--------|-------------------|--------------------------------------------------------------------------------------------------------------|----------|-------------|
| FR-004 | Register guests   | As a front desk agent, I want to register a guest, so that I can assign them to a reservation.              | High     | Implemented |
| FR-005 | Find guests       | As a front desk agent, I want to find a guest by last name, so that I can check their details.              | High     | Implemented |
| FR-006 | Book rooms        | As a front desk agent, I want to reserve a room type for a guest, so that a room is held for their stay.    | High     | Implemented |
| FR-012 | Upcoming arrivals | As a front desk agent, I want to see the reservations arriving in a period so that I can prepare check-ins. | High     | Implemented |

## Non-Functional Requirements

| ID      | Title                 | Requirement                                                                                             | Category    | Priority | Status      |
|---------|-----------------------|---------------------------------------------------------------------------------------------------------|-------------|----------|-------------|
| NFR-004 | Arrival List Response | The arrival list of a period with up to 500 reservations is shown within 1 second for 95% of requests. | Performance | High     | Implemented |
| NFR-005 | Search As You Type    | The Guests view updates the list while the agent types a last name, without reloading the page.        | Usability   | Medium   | Open        |
