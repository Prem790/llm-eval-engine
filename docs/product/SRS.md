# Software requirements • proposed v0.1

An application engineer creates cases or reviews failures. An integration author supplies trusted execution settings. A release owner approves a reference and sets policy. CI consumes the decision. These are responsibilities within a trusted workspace, without server-side accounts or role enforcement.

## Functional requirements

| ID | Required observable behaviour |
| --- | --- |
| R01 | Resolve strict YAML settings and validate all inputs before invoking user programs. Report safe field paths and record numbers. |
| R02 | Stream manual JSONL cases or import JSON/JSONL traces. Preserve provenance through explicit human promotion. Reject duplicate IDs. |
| R03 | Produce one application outcome per case repetition from saved evidence, a trusted command or an HTTP endpoint. Identify evidence origin. |
| R04 | Resolve eight evaluator kinds, including language-neutral custom checks. Preserve quality, timeout, skip and error distinctions. |
| R05 | Bound work and retries, charge every attempt and stop dispatch on cancellation or exhaustion. |
| R06 | Store local history and atomically checkpoint completed work. Resume only compatible work and surface uncertain external effects. |
| R07 | Explicitly approve immutable, versioned reference evidence. Detect incompatible checks and protect prior approvals. |
| R08 | Compare individual checks and aggregate repetitions. Explain policy outcomes, including a single critical regression among broader gains. |
| R09 | Provide non-interactive CI, stable JSON, readable terminal output, historical reports and documented exit codes. |
| R10 | Support a consumer-defined TypeScript check and an unrelated support workflow without domain imports in the engine. |
| R11 | Require external grants for executable and HTTP bindings. Protect CI reference evidence, required checks and policy from candidate changes. |
| R12 | Block newly failing critical additions by default. Exclude new keys from paired pass rate, quality and regression counts. Report the independent guard and count. |
| R13 | Reserve per-attempt live cost ceilings when budgeted. Reconcile uncertain operations using trusted evidence or abandon safely. |

## Quality requirements

| ID | Acceptance boundary |
| --- | --- |
| N01 | Default tests and recorded examples need no paid calls or external network. Imported content grants no execution capability. Apply the [threat model](../architecture/THREAT_MODEL.md). |
| N02 | Given identical frozen evidence and policy, ordering, pair classifications, metrics and decisions agree across supported systems. Volatile IDs and timing may differ. |
| N03 | Target Python 3.11+, Windows, Linux and macOS. Meet the proposed [resource targets](../testing/TESTING.md) on the declared reference fixture. |
| N04 | Emit text status labels without relying on colour. Keep JSON free of logs, raw inputs and credentials. |
| N05 | A missing required outcome cannot produce release approval. Preserve accepted evidence across a crash and reject incompatible resumes before dispatch. |

## Scope boundary

Hybrid support means choosing recorded or live evidence for a run. Separate runs can examine the same dataset. Replaying an old answer cannot establish changed generator behaviour. One application source per run keeps provenance explicit. No automatic fallback to live calls.

Defer native function adapters, automatic Python/TypeScript tracing SDKs, hosted APIs and persistence, dashboards, tenants, distributed workers, model judges, semantic similarity and statistical significance. See [traceability](../testing/TESTING.md) for verification plans.
