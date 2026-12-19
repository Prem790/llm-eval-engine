# Data contracts and persistence • proposed v0.1

## Wire rules

UTF-8 JSON objects, one per nonblank JSONL line. Reject blank lines, duplicate keys, unknown fields, invalid Unicode, nonfinite numbers, unsafe integers outside ±(2^53−1), excessive depth and unsupported versions. A final newline is optional. Use strict Pydantic validation after decoding with explicit field validators for formats and bounds. [Strict mode](https://docs.pydantic.dev/latest/concepts/strict_mode/) alone does not define this wire contract. Never coerce a numeric string to a number.

All top-level examples use `schema_version: 1` (required integer). Embedded records inherit the enclosing version unless explicitly versioned. Fields are required unless marked ? (absent by default) or given a default. Null is legal only inside arbitrary JSON values. IDs are case-sensitive ASCII `[A-Za-z0-9][A-Za-z0-9_.-]{0,63}`, never interpreted as paths. Versions are positive integers unless labelled revision (nonempty string). Times are UTC RFC 3339 with Z. Durations are nonnegative integer milliseconds. Costs are nonnegative integer USD millionths. Hashes are lowercase SHA-256 hex. Examples below use JSON projections where stated.

## Source and intent

| Record | Fields and invariants | Invalid input |
| --- | --- | --- |
| Trace | trace_id ID, input JSON, output? JSON, spans list default [], captured_at? time. A span has span_id ID, name string, parent_id? ID, duration_ms? duration. Unique acyclic parents within trace. | Reject entire import on duplicate trace, dangling parent or unsafe data. |
| TestCase | case_id ID, version, input JSON, severity normal (default) or critical, checks nonempty list of distinct evaluator IDs, provenance? object below, label? string. Each check encodes an expectation. | Reject duplicate IDs even across versions in a dataset. Reviewed changes to input, severity or checks require a version bump. |
| Dataset | dataset_id ID, version, cases ordered list of TestCase. On disk the config supplies ID and version, JSONL supplies one TestCase per line. | Reject empty datasets, conflicts or changed content under a known immutable version. |
| EvaluatorSpec | evaluator_id ID, version, kind enum and config object per [evaluator spec](../specifications/EVALUATION_SPEC.md). Registry key is (case_id, evaluator_id) for instances. | Duplicate kind registrations, unknown kinds and invalid options stop planning. |

```json
{"schema_version":1,"trace_id":"t1","input":{"days":45},"output":"approve","spans":[{"span_id":"s1","name":"lookup","duration_ms":7}]}
```

After redaction, assign a private trace digest and store a staged trace under its unique ID. Accept one trace or an array for JSON, one per line for JSONL. Import never executes payloads. The reviewer independently chooses safe input, ID, severity and expectations. The promotion operation adds provenance with trace_id, reviewed_at time and review_id ID (opaque approval reference). Retain the digest locally in the import index. Never use production account identifiers. A manual case omits provenance. Keep the reference through revisions. Record a recurrence by following the same case/check key from fail through fix to later regression.

Example dataset descriptor and its single JSONL record, respectively. The nested check illustrates EvaluatorSpec.

```yaml
dataset: {dataset_id: refunds, version: 1, path: datasets/regressions.jsonl}
```

```json
{"schema_version":1,"case_id":"late","version":1,"input":{"days":45},"severity":"critical","checks":[{"evaluator_id":"policy","version":1,"kind":"exact_match","config":{"expected":"deny"}}],"provenance":{"trace_id":"t1","review_id":"review7","reviewed_at":"2026-01-01T00:00:00Z"}}
```

## Execution and approval records

| Record | Fields and invariants | Failure rule |
| --- | --- | --- |
| EvaluationRun | run_id unique generated ID, dataset_id ID, dataset_version version, dataset_hash hash, config_hash hash, application_id ID, revision, mode recorded/command/http, created_at time, state per [lifecycle](LLD.md), baseline_id? ID, finished_at? time. Immutable plan and policy referenced by run_id. | Refuse unknown state or mismatched snapshot. |
| EvaluationResult | run_id, case_id, evaluator_id IDs, evaluator_version version, repetition positive integer, status enum, duration_ms, reason bounded string, score? number [0,1], error_class? ID, metadata? safe object. Exactly one terminal row per planned check repetition. | Reject mismatched key, illegal combination or duplicate terminal write. See [status rules](../specifications/EVALUATION_SPEC.md). |
| Attempt | run_id, case_id, repetition, target app or check-prefixed key, number positive integer, state reserved/running/succeeded/failed/unknown, operation_id required for live calls, reserved_micro_usd? nonnegative integer, cost_micro_usd? integer, latency_ms? duration, error_class? ID. | Reserve the approved ceiling per live attempt. Absent ceiling means unknown. Persist absence as SQL NULL. |
| Checkpoint | run_id, case_id, repetition, state pending/running/complete/uncertain, generation positive integer for writer fencing. Results and attempt ledger determine completeness. | Refuse contradictory state or missing plan. |
| Baseline | baseline_id ID, version, run_id ID, approved_at time, approval_ref opaque ID, evidence object, evidence_hash hash. Evidence embeds the run, plan with comparison fingerprints and severity, results, repetition requirements and measured application metrics. No raw I/O or secrets. | Reject duplicate approval IDs and invalid digests. Preserve old versions. |
| ReleasePolicy | Optional numeric thresholds and booleans block_critical_regressions, block_new_critical_failures and require_complete_results (each defaults true) per [policy](../specifications/REGRESSION_SPEC.md). Freeze after default resolution. | Reject unknown properties and out-of-range values. |

Example run and baseline projections omit digests and embedded evidence for readability. Other rows show complete logical records.

```jsonl
{"schema_version":1,"run_id":"run_001","dataset_id":"refunds","dataset_version":1,"application_id":"support","revision":"a1","mode":"recorded","created_at":"2026-01-02T00:00:00Z","state":"complete","finished_at":"2026-01-02T00:00:01Z"}
{"schema_version":1,"run_id":"run_001","case_id":"late","evaluator_id":"policy","evaluator_version":1,"repetition":1,"status":"PASS","duration_ms":1,"reason":"Exact match","score":1}
{"schema_version":1,"run_id":"run_001","case_id":"late","repetition":1,"target":"app","number":1,"state":"succeeded","cost_micro_usd":0,"latency_ms":12}
{"schema_version":1,"run_id":"run_001","case_id":"late","repetition":1,"state":"complete","generation":1}
{"schema_version":1,"baseline_id":"base1","version":1,"run_id":"run_001","approved_at":"2026-01-03T00:00:00Z","approval_ref":"review8"}
```

Recorded metrics describe the historical application. Replay itself incurs zero inference spend. Attempt costs used for live budgets are separate from historical measurements.

## Identity procedure

1. Parse strictly, apply defaults and validate. Encode the selected JSON value with [RFC 8785 JCS](https://www.rfc-editor.org/rfc/rfc8785.html) using binary64 numbers, UTF-16 property ordering and unchanged Unicode strings. Preserve array order. Use a conforming implementation with published vectors. Plain sorted-key JSON is insufficient.
2. Hash UTF-8 canonical bytes of `[domain,1,value]` with SHA-256. Use distinct domains case, check, dataset, config, application, trace, evidence and plan. For streaming datasets hash the ordered list of per-record digests with dataset ID and version. Stream canonical array delimiters and members. The full record digest includes provenance. Preserve the input order as ordinal.
3. For comparison, case fingerprint covers schema, input and severity. Check fingerprint covers schema, kind, version, resolved expectation/config and trusted implementation revision or executable digest. Stable IDs align records. Case version changes trigger comparison of fingerprints. A changed check invalidates only its pair. Labels, review time, trace, dataset version, run IDs and application revision are informational for pairing. Require the same application_id and dataset_id. Repetition count and threshold are separate compatibility gates.
4. For resume, freeze the whole dataset digest, all fingerprints, repetition plan, execution settings, budget, policy, approved reference digest, mode and application identity (ID, revision, endpoint or argv, executable and dependency revision, or recorded file digest). Include engine contract version and credential reference names, exclude secret values and display options. Consumers must change revision when remote behaviour changes. An unverifiable revision blocks resume. A hash detects drift, it cannot authenticate an untrusted author.

## Resolution records

Use the same domain-separated canonical hashing procedure for trust,
workspace, bundle, policy, candidate_revision and resolution digests.
Hash the reviewed descriptor for trust and the manifest without its own
digest for bundle. Manifest members carry their own content hashes.
The protected launcher supplies the immutable source revision identifier
for candidate_revision. Hash the fully resolved policy including defaults.

Retain operation_id across retries. Store the application ceiling in the
frozen execution settings per [configuration](LLD.md#settings-contract).
Store any unknown liability separately from numeric totals. Record CI
bundle_hash, policy_hash, baseline_digest and candidate_revision_hash on
protected runs and include them in the frozen plan and report. Revalidate
authority before resume.

Operator record example for a confirmed undelivered attempt:

```json
{"schema_version":1,"resolution_id":"res1","run_id":"run_http","case_id":"late","repetition":1,"target":"app","number":1,"operation_id":"op_http","outcome":"not_executed","action":"retry","cost_micro_usd":0,"evidence_ref":"receipt1","approval_ref":"review9","resolved_at":"2026-01-04T00:00:00Z"}
```

All IDs and time fields follow the wire rules. Require outcome
not_executed, executed or unknown and action retry, abandon or settle.
Hold requires no file. Cost and opaque evidence_ref are mandatory for
retry and settle, optional together for abandonment. Unknown outcomes
cannot authorize retry. Settlement only updates a previously unresolved
liability. Apply [resolution rules](LLD.md#operator-reconciliation).
Reject mismatched, conflicting or stale records. An identical repeated
resolution ID and digest is a no-op. Keep records free of raw receipts.

## Portable evidence

The baseline evidence object contains schema_version 1, run (EvaluationRun),
plan (ordered array), results (ordered EvaluationResult array) and samples
(ordered application measurement array). Each plan entry contains case_id,
case_fingerprint, severity, evaluator_id, evaluator_version, check_fingerprint,
repetitions and minimum_success_rate. Each sample contains case_id, repetition,
optional latency_ms and cost_micro_usd, and measurement_id identifying the
consumer's measurement boundaries and units. Sample keys are unique per case
and repetition. A measurement without comparable provenance cannot contribute
to a relative resource gate. Only allowlisted diagnostic codes and generated
safe reasons enter portable evidence.

Hash this object under the evidence domain before approval. The digest shown
by report and supplied to approve covers exactly this projection. Exclude the
approval wrapper and its timestamp so approval cannot change the reviewed
digest. Reject duplicate or unplanned evidence, inconsistent identities,
invalid order and missing mandatory rows before writing an archive.

## SQLite layout

Local single-host storage. TEXT IDs, states, UTC times and validated JSON, INTEGER counters, ordinals and costs, REAL scores. All columns required except optional model fields. Composite keys below are ordered. Each child references the corresponding parent key. Enable foreign keys on every connection. Persist redacted metadata and hashes only. Re-read unchanged external inputs on resume.

| Table | Primary key | Other columns and constraints |
| --- | --- | --- |
| imports | trace_id | digest unique, staged relative path, imported_at |
| datasets | dataset_id, version | digest, schema_version |
| runs | run_id | dataset FK, run fields, plan_hash, policy_json, settings_json (sanitised), baseline_digest, bundle_hash, policy_hash and candidate_revision_hash required in protected CI, generation, heartbeat, spent, reserved, unknown_liability_count, elapsed_ms |
| cases | run_id, case_id | run FK, ordinal unique within run, version, fingerprint, severity, trace_ref optional, repetitions, minimum_success_rate |
| checks | run_id, case_id, evaluator_id | case FK, ordinal unique per case, fingerprint, evaluator_version, kind |
| checkpoints | run_id, case_id, repetition | case FK, state, generation, measurement_id, optional final latency_ms and cost_micro_usd |
| attempts | checkpoint key, target, number | checkpoint FK, attempt fields, safe error code |
| resolutions | resolution_id | attempt FK, unique record digest, validated resolution fields. Append in the same transaction as ledger and state changes. |
| results | checkpoint key, evaluator_id | checkpoint and check FKs, result fields |
| approvals | baseline_id | version unique, source run ID, digest, archive path, approved_at, approval_ref. Rebuildable index of immutable files. |

Trace references and approval source IDs are historical values without deletion dependencies. Enforce enum CHECKs, positive repetitions/attempts, nonnegative ledgers, score bounds and status/score consistency. Index runs(dataset_id,created_at), checkpoints(run_id,state), results(run_id,status), cases(trace_ref) and attempts(run_id,state). Index child keys used for joins. Use bound parameters for values and static SQL identifiers.

```mermaid
erDiagram
  DATASETS ||--o{ RUNS : identifies
  RUNS ||--|{ CASES : plans
  CASES ||--|{ CHECKS : defines
  CASES ||--|{ CHECKPOINTS : repeats
  CHECKPOINTS ||--o{ ATTEMPTS : charges
  ATTEMPTS ||--o{ RESOLUTIONS : reconciles
  CHECKPOINTS ||--o{ RESULTS : records
  CHECKS ||--o{ RESULTS : measures
```

Use one bounded writer queue and a dedicated worker thread owning its connection. Use short read snapshots on separate worker-owned connections. [SQLite WAL](https://www.sqlite.org/wal.html) allows concurrent readers with one writer. Require local disk, synchronous FULL, bounded busy wait (5 s), short transactions and rollback on failure. Never hold a write transaction across external I/O. Close cursors and drain the writer before closing connections. Use SQLite backup for a consistent copy. Keep WAL sidecars together.

Permit one active mutating operation per workspace via an exclusive OS file lock released on process death. Other writers fail busy, readers see committed snapshots. On reacquisition validate integrity, increment generation transactionally and fence stale writes. Heartbeat alone cannot transfer ownership. Use user_version for ordered migrations under exclusive maintenance with backup and transactional rollback. Reject newer schemas. On corruption stop, preserve files and restore a known-good backup. Never silently recreate a requested run.

Retain history locally until explicit owner cleanup. Delete only inactive runs after backup, removing children in one transaction. Keep approvals independently recoverable. Purge staged traces and reports separately under consumer retention rules. No implicit cloud sync or automatic expiration.
