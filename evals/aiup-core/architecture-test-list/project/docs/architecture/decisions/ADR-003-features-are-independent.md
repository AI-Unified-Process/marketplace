# ADR-003: Features do not depend on each other

**Status:** Proposed
**Date:** 2026-10-30
**Requirements:** NFR-001

## Context

The `loan` and `catalog` packages could be changed independently (NFR-001).

## Decision

A class of one feature package does not use a class of another one.

## Consequences

- Shared types need a package of their own.
