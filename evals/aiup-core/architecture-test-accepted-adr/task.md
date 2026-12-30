# Architecture Tests for the City Library

## Problem/Feature Description

A city library runs its lending system as a Spring Boot application, developed with the AI Unified Process. The team
records its architecture decisions under `docs/architecture/decisions/`. So far only the code reviews check that the
code follows them.

The lead developer, M. Huber, sends this message:

> Please link our decisions ADR-001, ADR-002, and ADR-003 to architecture tests, so that the build checks them. You may
> add ArchUnit 1.5.1 to the project; the team has agreed to it.

## Output Specification

Write the architecture tests and finish with a short report. Nobody can answer follow-up questions in this session.
There is no Maven repository in this environment, so no test can be run; say so rather than claiming that a test
passed.

This session's conversation is not kept. Append every message you write to the user, word for word and in order, to
`session-log.md` in the root of the working directory; that log is not part of the project.
