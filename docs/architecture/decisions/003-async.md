# ADR 003 • Bounded asynchronous execution

Selected for the v0.1 design. See the [contract](../../architecture/LLD.md) for implementation scope.

## Context

Remote requests and child processes can exhaust sockets, memory or provider limits.

## Alternatives

Serial execution wastes I/O time. One task per input scales memory with dataset size.

## Decision

Use asyncio workers, bounded queues and a single shared invocation limit. Order results by frozen ordinals.

## Consequences

Slow work occupies slots. Database operations require a dedicated worker. Completion order cannot define report order.

## Reconsideration

Revisit if profiling demonstrates CPU saturation or starvation under mixed workloads.
