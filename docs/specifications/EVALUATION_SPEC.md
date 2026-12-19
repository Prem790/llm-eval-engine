# Evaluators • proposed v0.1

Resolve (kind, evaluator_id, version, config) at planning. Reject unknown options, duplicate IDs within a case or duplicate registry registrations. Use [EvaluationResult](../architecture/DATA_MODELS.md) for every terminal check. Each check is required. Built-ins execute in-process. One check consumes one successful application outcome and cannot mutate another check's input.

| Status | Score | Meaning |
| --- | --- | --- |
| PASS | 1 | Requirement satisfied |
| FAIL | 0 | Valid evidence contradicts requirement |
| ERROR | absent | Protocol, runtime or execution failure |
| TIMEOUT | absent | Deadline expired |
| SKIPPED | absent | Unavailable prerequisite or metric |

Require a safe reason for every result and error_class only for the last three statuses. Missing evidence has no quality score. Valid JSON of the wrong expected shape is a FAIL for content checks. Invalid adapter envelopes yield ERROR. Reject invalid check configuration before dispatch. All examples below show PASS/1 and FAIL/0 respectively.

| Kind | Required config and operation | Pass example | Fail example |
| --- | --- | --- | --- |
| exact_match | expected any JSON. Deep equality, ordered arrays, unordered object keys, numeric equality, booleans distinct from integers. | expected `"deny"`, output `"deny"` | `"Deny"` |
| contains | value nonempty string. Literal case-sensitive contiguous substring of string output. | value `"ok"` in `"token ok"` | `"OK"` |
| regex | pattern nonempty string. Unanchored search, case-sensitive, no implicit multiline. | `"^A[0-9]+$"` on `"A7"` | `"A"` |
| json_schema | schema object. Validate native JSON without coercion or default insertion. | `{"type":"integer"}` on 3 | `"3"` |
| numeric_range | min and/or max finite numbers, min ≤ max. Inclusive bounds on a JSON number excluding bool. | min 1, max 3, output 3 | 3.1 |
| latency | max_ms nonnegative integer. Compare measured application latency ≤ limit. | limit 100, measured 100 | 101 |
| cost | max_micro_usd nonnegative integer. Compare total application cost ≤ limit. | limit 20, measured 0 | 21 |
| custom | binding trusted ID, params object default {}. Delegate one predicate to its declared revision. | queue required, observed queue | observed direct call |

Exact matching uses original Unicode with no trimming or case folding. Empty strings are valid subjects. Missing metrics yield SKIPPED/missing_metric. Invalid measurements are protocol errors. Unsupported regex constructs fail planning. Oversized subjects or runtime resource failures yield ERROR, never a fabricated mismatch. Apply [limits](../architecture/THREAT_MODEL.md).

For [JSON Schema 2020-12](https://json-schema.org/draft/2020-12) support only type (single primitive or container name), properties, required, boolean additionalProperties, items (single schema), enum, minimum and maximum. Reject other keywords, references and invalid schemas during validation. Bound schema depth to 16, encoded size to 64 KiB and total visited instance/schema pairs to 100,000. Budget overflow yields ERROR. Report a safe keyword and path without instance values.

## Custom protocol

Require an [external custom grant](../architecture/THREAT_MODEL.md#external-trust-registry)
for each binding. Validate params against its approved schema. A declaration
in the dataset or project YAML alone cannot authorise execution.

A trusted settings entry under `evaluators` maps the binding ID to argv, cwd, env_allow and required revision. Use the [shared process protocol](ADAPTER_SPEC.md) with the evaluator deadline (default 10 s). Resolve and fingerprint the binding before loading data. A dataset can only reference an approved binding. Params are inert validated JSON. No imports from staged traces.

```yaml
evaluators:
  queue:
    argv: [node, evaluators/queue.js]
    revision: q1
    cwd: .
    env_allow: []
```

Request object includes the following required keys. Application measurements are optional. No secrets or unrelated trace history are included.

```json
{"schema_version":1,"run_id":"run_001","case_id":"orders","repetition":1,"evaluator_id":"via_queue","evaluator_version":1,"input":{"order":7},"application":{"schema_version":1,"status":"OK","output":{"transport":"direct"}},"params":{"required":"queue"}}
```

```json
{"schema_version":1,"status":"FAIL","score":0,"reason":"Expected queue transport"}
```

Return version, PASS/FAIL/ERROR/SKIPPED, reason and corresponding score or error_class. Optional metadata follows the same safety limits. TIMEOUT is assigned by the engine. The engine supplies all identity and duration fields. Reject forged identities, invalid status/score pairs and malformed JSON as ERROR/protocol_error. A valid FAIL uses exit zero. A nonzero exit means execution failed. Run trusted Python, Node.js, compiled TypeScript or an explicitly configured runtime using the same JSON boundary. Do not retry evaluator faults.
