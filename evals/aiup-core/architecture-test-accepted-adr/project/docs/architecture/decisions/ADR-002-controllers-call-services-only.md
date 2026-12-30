# ADR-002: Controllers call services only

**Status:** Accepted
**Date:** 2026-09-21
**Requirements:** NFR-001

## Context

Controllers that query the database themselves have to change with every change to the database access (NFR-001).

## Decision

A `@RestController` calls the `@Service` classes of its feature and never a `@Repository`. The team checks in every
code review that a service method covers one business operation.

## Consequences

- A simple read needs a service method that only passes the call on.
- **Alternatives considered:** repositories in controllers for reads; rejected, because reads change most often.
