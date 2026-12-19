# ADR 001 • Local-first architecture

Selected for the v0.1 design. See the [contract](../../architecture/HLD.md) for implementation scope.

## Context

A developer must reproduce reviewed failures offline without sending private traces to a service.

## Alternatives

A hosted controller simplifies sharing but introduces authentication and operational dependencies. A single CLI script entangles policy with transport.

## Decision

Compose six modules in one local Python process with consumer-owned inputs and replaceable execution and persistence boundaries.

## Consequences

Recorded evaluations can run without a server. Access control and backups remain workspace responsibilities.

## Reconsideration

Revisit when measured collaboration or workload needs cannot be met on one host.
