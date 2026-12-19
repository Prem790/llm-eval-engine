# ADR 010 • Framework-independent adapters

Selected for the v0.1 design. See the [contract](../../specifications/ADAPTER_SPEC.md) for implementation scope.

## Context

Applications expose diverse command and network boundaries.

## Alternatives

Importing each framework or embedding consumer SDKs ties lifecycle and dependencies to the engine.

## Decision

Normalize recorded, command and HTTP outcomes into one contract. Keep consumer translation outside the core.

Require an [external grant](../THREAT_MODEL.md#external-trust-registry)
for executable bindings and HTTP destinations. This adds provisioning
work but prevents a workspace from approving itself.

## Consequences

Wrappers must report trustworthy cost and revision data. Remote integrations need explicit replay and network policy.

## Reconsideration

Revisit if a common integration cannot preserve evidence through these three boundaries.
