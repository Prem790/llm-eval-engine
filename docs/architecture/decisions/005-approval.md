# ADR 005 • Explicit baseline approval

Selected for the v0.1 design. See the [contract](../../specifications/REGRESSION_SPEC.md) for implementation scope.

## Context

An automated reference refresh can normalise a regression.

## Alternatives

Latest successful CI run is convenient but loses reviewer intent. A mutable file alone loses history.

## Decision

Bind explicit approval to reviewed evidence, archive immutable versions and replace the active reference with an expected previous ID.

Pin the baseline and policy together through a [protected CI source](../THREAT_MODEL.md#protected-ci-gate).
Candidate changes require a separate approval path to become gate inputs.

## Consequences

Review adds friction and storage. Concurrent stale approvals fail safely. Protect reviewer authority outside the tool.

## Reconsideration

Revisit when signed approvals or multi-party review are required.
