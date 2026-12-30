# ADR-004: SQL through JdbcTemplate

**Status:** Superseded
**Date:** 2026-10-12
**Requirements:** NFR-001
**Superseded by:** ADR-005

## Context

The SQL of a feature stays in one place (NFR-001).

## Decision

Repositories use `JdbcTemplate`; `JdbcClient` is not used.

## Consequences

- One way to write a query.
