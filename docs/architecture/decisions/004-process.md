# ADR 004 • Trusted subprocess evaluators

Selected for the v0.1 design. See the [contract](../../specifications/EVALUATION_SPEC.md) for implementation scope.

## Context

Consumers need domain checks written in languages such as TypeScript.

## Alternatives

In-process plugins couple runtimes and failure handling. Containers add deployment requirements.

## Decision

Use a reviewed argument vector and a versioned one-object JSON exchange over standard streams.

## Consequences

Startup cost buys language independence and termination control. Children retain local account privileges. No hostile-code sandbox is promised.

## Reconsideration

Revisit for untrusted execution requirements or demonstrated startup bottlenecks.
