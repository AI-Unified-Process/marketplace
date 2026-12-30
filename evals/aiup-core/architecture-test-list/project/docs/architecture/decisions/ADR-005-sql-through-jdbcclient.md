# ADR-005: SQL through JdbcClient, in repositories only

**Status:** Accepted
**Date:** 2026-10-12
**Requirements:** NFR-001
**Supersedes:** ADR-004

## Context

The SQL of a feature stays in one place (NFR-001), and `JdbcClient` maps records without a row mapper.

## Decision

Only `@Repository` classes use `JdbcClient`. `JdbcTemplate` is not used.

## Consequences

- The repositories that use `JdbcTemplate` were migrated.
