# ADR 007 • Configurable repetitions

Selected for the v0.1 design. See the [contract](../../specifications/REGRESSION_SPEC.md) for implementation scope.

## Context

One response may be unrepresentative. Additional calls have real cost.

## Alternatives

A fixed large sample wastes budget. Retrying failed assertions selectively biases results.

## Decision

Default to one sample and allow a critical-case count and minimum success fraction. Track retries separately.

## Consequences

Require complete sampling for quality claims. Changed sampling plans break comparability. Fractions carry no significance claim.

## Reconsideration

Revisit when validated user needs justify statistical tests.
