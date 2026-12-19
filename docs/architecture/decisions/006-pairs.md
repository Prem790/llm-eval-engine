# ADR 006 • Behavioural comparison

Selected for the v0.1 design. See the [contract](../../specifications/REGRESSION_SPEC.md) for implementation scope.

## Context

Aggregate improvements can conceal a formerly passing critical check.

## Alternatives

Global averages hide individual failures. Matching raw text ignores behavioural equivalence.

## Decision

Pair stable case and evaluator IDs, validate fingerprints and classify individual outcomes before evaluating gates.

Apply a separate default-on guard for newly introduced critical failures.
This covers unpaired additions while preserving the paired denominator.

## Consequences

Changed criteria can reduce coverage and require new reference evidence. New keys do not inflate paired pass rate or quality. Changing a case's check set excludes it from cost and latency comparisons.

## Reconsideration

Revisit if migration mappings can preserve equivalence with auditable evidence.
