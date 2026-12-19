# ADR 009 • Checkpointing and recovery

Selected for the v0.1 design. See the [contract](../../architecture/LLD.md) for implementation scope.

## Context

Interruptions can waste paid calls and leave ambiguous external effects.

## Alternatives

Restarting repeats completed work. End-only reports lose partial progress. Per-check replay would require retained application payloads.

## Decision

Commit each case repetition with all its checks. Persist attempts and reservations independently before dispatch. Resume only compatible snapshots.

Require [operator evidence](../LLD.md#operator-reconciliation) before
reissuing uncertain external work. Permit permanent abandonment with
outstanding charges retained.

## Consequences

Uncommitted checks can repeat. Uncertain remote operations may require intervention. Disk durability adds latency.

## Reconsideration

Revisit if repetition cost justifies encrypted intermediate storage or automated provider reconciliation.
