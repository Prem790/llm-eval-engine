# CLI and reports • proposed v0.1

The installed argparse command currently supports help and version. The proposed [Typer command tree](https://typer.tiangolo.com/tutorial/commands/) belongs to future implementation. All examples below are design examples.

## Invocation

Prefix examples with `llm-eval`. Uppercase words in the syntax column are required positional values. Defaults below assume a consumer working directory of `evals/`. Common options follow the leaf command: `--config PATH` (eval.config.yaml), `--json` (off), `--verbose` (off), `--ci` (off). Allow --help without configuration and top-level --version. No automatic approval prompts. CI disables progress, colours and prompts. JSON suppresses progress. Verbose diagnostics use sanitised stderr only. Unknown flags, invalid combinations and malformed inputs exit 2. Operational failures exit 3. Successful non-gating commands exit 0.

| Syntax | Options, defaults and result | Failure and exit | Example |
| --- | --- | --- | --- |
| init | --dir PATH (evals/ from current directory). Create skeleton and ignore .local/. No network. | Existing destination refused 2, I/O 3 | `init --dir evals` |
| validate | Resolve settings, dataset, registry and plan bounds offline. Show counts. | Invalid declaration 2, unreadable file 3 | `validate --json` |
| import FILE | Infer .json/.jsonl. Stage sanitised traces locally. Optional --reviewed-case PATH with --review-ref ID promotes one staged trace. | Duplicate, missing review or bad record 2. Storage 3. | `import failure.json` |
| run | --concurrency N, --repetitions N per [defaults](../architecture/LLD.md). --baseline REF optional. --resume RUN optional. Emit run ID and summary. | Gated 0–4. Ungated complete 0 even with FAIL checks, incomplete 3, budget 4. | `run --baseline approved --ci` |
| compare RUN | --baseline REF defaults approved. Recompute from saved evidence and frozen candidate policy. No new execution. | Gate 0–4. Unknown run 3. | `compare run_001 --json` |
| baseline approve RUN | Require --digest HASH and --review-ref ID. --replace ID required only when replacing. Return immutable ID and version. | CI forbidden or bad flags 2. Stale approval, incomplete evidence or write error 3. | `baseline approve run_001 --digest "$HASH" --review-ref review8` |
| baseline list | Show approved pointer and archives in descending version order. Empty list allowed. | Corrupt index without readable archive 3 | `baseline list` |
| history | --limit N default 20, range 1–1000. Newest first, run ID breaks ties. | Invalid limit 2, storage 3 | `history --limit 5` |
| report RUN | Render saved evidence and evidence digest. --output PATH defaults stdout. Refuse overwrite. | Read/write failure 3. Viewing a failed gate still exits 0. | `report run_001 --json` |
| doctor | Diagnose workspace access, schema support, configured runtime presence and missing credential names without calls. | Bad settings 2, unavailable prerequisite 3 | `doctor --verbose` |

Promotion syntax: `llm-eval import t1 --reviewed-case reviewed.json --review-ref review7`. In this mode FILE is the staged trace ID. The reviewer supplies a complete case without provenance. Attach provenance, validate uniqueness and publish the revised JSONL by atomic replacement. Require an updated dataset version before the next run. No inferred expectations. Disable promotion in CI.

`llm-eval run --resume run_001` uses the pinned reference and plan. Reject baseline or execution overrides. Locally resolve REF as approved or an archived ID. An absent local reference yields INCONCLUSIVE before live spend. An ungated run reports evidence only. Inspect its digest before baseline approval.

### Protected execution and recovery

The [protected launcher](../architecture/THREAT_MODEL.md#protected-ci-gate)
forces CI mode independently of candidate flags. CI run requires
`--baseline approved` or an already gated resume. CI compare accepts only
the protected approved reference and trusted evidence for the bound revision.
Local compare uses the saved policy. CI requires its digest to match the
protected policy. Reject forbidden flags (2). Fail on missing authority,
policy substitution, stale evidence or grant drift (ERROR / 3).
Offline validate and doctor cannot grant execution rights.

Local resume consumes [operator records](../architecture/LLD.md#operator-reconciliation)
before dispatch. List unresolved operation IDs, disposition and reserved or
unknown charges. Hold, abandonment or settlement-only handling exits 3
without further execution, unless a budget incident takes precedence (4).
An abandoned run permits only outstanding charge settlement. CI cannot
consume resolutions. A reconciled retry follows normal run exit rules.
Use the [decision table](REGRESSION_SPEC.md) for gated results.

## Reporting contract

Expose `counts.new_critical_failures` independently of regressions.
List each affected key and whether the guard is enabled. Emit reason
`new_critical_failure` for blocking keys. Protected reports include
bundle_hash, policy_hash, baseline_digest and candidate_revision_hash.
Do not expose grant contents or billing receipts.

One UTF-8 JSON document on stdout, newline terminated, including on command errors when --json is selected. For --output write the document there instead. No banners, escape codes or secret data. Top-level fields are schema_version 1, command string, exit_code integer, and data object or error object {code, message}. Text reports print decision, failing policy, affected IDs, coverage and next action. Interactive progress on stderr counts committed units. Store run reports atomically under .local/reports/ by unique report ID.

For evaluated comparisons include run_id, baseline_id when resolved, decision, reasons (ordered safe codes with affected keys and threshold/observed values when applicable), counts, metrics, ordered pairs and excluded reasons. Undefined metrics use null with an explanation. A run report also includes evidence_hash, ordered [result records](../architecture/DATA_MODELS.md) and attempt totals. Preserve the original decision on subsequent report reads. Re-comparisons produce separate reports. Example projection:

```json
{"schema_version":1,"command":"compare","exit_code":1,"data":{"run_id":"run_002","baseline_id":"base1","decision":"FAIL","reasons":[{"code":"critical_regression","case_id":"orders","evaluator_id":"via_queue"}],"counts":{"paired":5,"regressions":1,"fixes":2},"metrics":{"pass_rate":0.8},"pairs":[{"case_id":"orders","evaluator_id":"via_queue","classification":"regression"}]}}
```

Exit 0 approves a release only for a gated run or compare. Exit 1 indicates quality policy failure, 2 invocation or validation failure, 3 execution failure or inconclusive evidence, 4 budget exhaustion. If reporting fails, surface an operational error on stderr and never signal success.
