# Schemata consumer design • proposed v0.1

Schemata owns adapters, fixtures, diagram semantics, trusted runtimes and policy in its own [consumer workspace](../architecture/HLD.md). The engine only sees the [application envelope](../specifications/ADAPTER_SPEC.md) and [evaluator protocol](../specifications/EVALUATION_SPEC.md). These names and paths are illustrative. No endpoint or binary is assumed deployed.

| Case | Consumer evidence | Check |
| --- | --- | --- |
| schema | Structured design | json_schema for the supported subset, custom validation for full consumer schema |
| render | PlantUML rendering result | Custom valid predicate over sanitised renderer evidence |
| components | Component identifiers and links | Custom consistency across views |
| sequence | Ordered interactions | Custom participants and direction |
| orders | Queue and direct call edges | Custom required mediation |
| latency | Generation time | latency with max_ms 60000 |
| cost | Generation spend | cost with max_micro_usd 50000 |

Use the [five-case fixture](../testing/ACCEPTANCE_CRITERIA.md) for the core demonstration. Add the two resource cases separately. The following small fixture projects a design to the observed order-to-delivery transport. A real consumer must derive it from both component and sequence views, flagging any direct bypass even when a queue also exists.

```json
{"schema_version":1,"case_id":"orders","version":1,"severity":"critical","input":{"order":7},"checks":[{"evaluator_id":"via_queue","version":1,"kind":"custom","config":{"binding":"queue","params":{"required":"queue"}}}]}
```

Build the consumer's TypeScript evaluator into the trusted Node entry point shown in the evaluator spec. A registered runtime may also execute TypeScript directly. Read a single JSON request from stdin, validate version and data shape, compare observed transport with required transport, and emit one JSON result. Exit zero for a valid negative finding. Missing or unusable evaluator evidence must be reported explicitly. Never read execution settings from diagram content.

## Three alternative application settings

Provision [external grants](../architecture/THREAT_MODEL.md#external-trust-registry)
for the queue evaluator and each live source before use. In protected CI,
publish reviewed checks, baseline and release policy independently of
the candidate. Even a newly added critical queue check blocks on FAIL
by default, separately from the paired regression count.

Use one application block per run with the same dataset and approved queue binding. For recorded mode use `application: {application_id: schemata, revision: s1, mode: recorded, path: .local/orders.jsonl}` with this record:

```json
{"schema_version":1,"application_id":"schemata","revision":"s1","case_id":"orders","repetition":1,"result":{"schema_version":1,"status":"OK","output":{"transport":"queue"}}}
```

Approve the reviewed passing reference. For an offline negative candidate use revision s2 in both places and change transport to direct. This demonstrates a validator outcome. For fresh generation after a prompt change use a trusted command or HTTP binding.

```yaml
application:
  application_id: schemata
  revision: s2
  mode: command
  argv: [node, adapters/generate.js]
  replay_safe: false
```

```yaml
application:
  application_id: schemata
  revision: s2
  mode: http
  url: https://schemata.example.test/evaluate
  token_env: SCHEMATA_TOKEN
  replay_safe: false
```

Both wrappers accept the common request and return e.g. `{"schema_version":1,"status":"OK","output":{"transport":"direct"}}`. Under the critical guard, `llm-eval run --baseline approved --ci` would report orders/via_queue and exit 1. Restoring queue mediation in a fresh revision yields 0 if all other gates pass. CI on external contributions must restrict execution to protected offline fixtures.
