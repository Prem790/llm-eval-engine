# ADR 002 • Hybrid storage and SQLite

Selected for the v0.1 design. See the [contract](../../architecture/DATA_MODELS.md) for implementation scope.

## Context

Expectations require reviewable diffs. Run state requires atomic multi-row progress.

## Alternatives

All JSONL makes crash reconstruction difficult. PostgreSQL requires a running service.

## Decision

Use YAML settings, JSONL cases, JSON/JSONL traces, JSON approvals and reports, and SQLite history. Validate wire contracts with Pydantic.

## Consequences

Serialise writes and reject simultaneous mutating runs in one workspace. Reconcile approval files and derived indexes after interruption.

## Reconsideration

Revisit if multiple writers or migration downtime block deployment.
