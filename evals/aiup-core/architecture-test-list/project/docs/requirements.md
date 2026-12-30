# Requirements Catalog — City Library

**Last updated:** 2026-11-02

## Functional Requirements

| ID     | Title         | User Story                                                                                     | Priority | Status      |
|--------|---------------|------------------------------------------------------------------------------------------------|----------|-------------|
| FR-001 | Lend a book   | As a librarian, I want to record a loan so that the library knows who has the book.            | Must     | Implemented |
| FR-002 | Browse titles | As a member, I want to browse the titles of the catalog so that I find a book to borrow.       | Must     | Implemented |

## Non-Functional Requirements

| ID      | Title           | Requirement                                                                                              | Category        | Priority | Status |
|---------|-----------------|----------------------------------------------------------------------------------------------------------|-----------------|----------|--------|
| NFR-001 | Maintainability | A change to the database access of one feature requires no change to a class of the web layer.           | Maintainability | Must     | Open   |

## Constraints

| ID    | Title    | Constraint                                                                 | Status |
|-------|----------|----------------------------------------------------------------------------|--------|
| C-001 | Database | Data is stored in the PostgreSQL 17 cluster the city's data centre operates. | Open   |
