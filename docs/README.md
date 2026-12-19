# Developer documentation

**Proposed v0.1 design.** The current [package](../README.md) exposes help and version reporting. The commands, schemas, thresholds and integrations below describe intended behaviour. They have no implementation or benchmark evidence in this design.

Start with the [critical regression example](testing/ACCEPTANCE_CRITERIA.md). Follow one case from a reviewed trace through execution to a policy decision. A consumer integrating an application can start with the adapter contract.

| Authoritative document | Owns |
| --- | --- |
| [Requirements](product/SRS.md) | Release scope, requirement IDs and exclusions |
| [System design](architecture/HLD.md) | Components, lifecycle and workspace boundaries |
| [Execution](architecture/LLD.md) | Configuration, scheduling, budgets and resume |
| [Data models](architecture/DATA_MODELS.md) | Wire fields, fingerprints, persistence and migration |
| [Threat model](architecture/THREAT_MODEL.md) | Trust boundaries, parser and resource limits |
| [Applications](specifications/ADAPTER_SPEC.md) | Recorded, command, HTTP and shared process transport |
| [Evaluators](specifications/EVALUATION_SPEC.md) | Check configurations and terminal outcomes |
| [Regression](specifications/REGRESSION_SPEC.md) | Approval, compatibility, formulas and decision precedence |
| [CLI](specifications/CLI_SPEC.md) | Command syntax, reporting and exit contract |
| [Test strategy](testing/TESTING.md) | Traceability, proposed coverage and workloads |
| [Acceptance](testing/ACCEPTANCE_CRITERIA.md) | Release scenarios and independent support example |
| [Schemata](integrations/SCHEMATA_INTEGRATION.md) | Consumer-owned integration examples |

## Architecture decisions

- [001 • Local-first architecture](architecture/decisions/001-local.md)
- [002 • Hybrid storage and SQLite](architecture/decisions/002-storage.md)
- [003 • Bounded asynchronous execution](architecture/decisions/003-async.md)
- [004 • Trusted subprocess evaluators](architecture/decisions/004-process.md)
- [005 • Explicit baseline approval](architecture/decisions/005-approval.md)
- [006 • Behavioural comparison](architecture/decisions/006-pairs.md)
- [007 • Configurable repetitions](architecture/decisions/007-samples.md)
- [008 • Typer migration](architecture/decisions/008-cli.md)
- [009 • Checkpointing and recovery](architecture/decisions/009-resume.md)
- [010 • Framework-independent adapters](architecture/decisions/010-adapters.md)

## Design details awaiting review

Review the [external trust registry and CI gate](architecture/THREAT_MODEL.md#external-trust-registry),
[operator reconciliation](architecture/LLD.md#operator-reconciliation) and
[critical failure guards](specifications/REGRESSION_SPEC.md) against the
acceptance fixtures. Safe regex and schema libraries and platform-specific
child containment remain implementation choices.
