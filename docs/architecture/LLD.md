# Execution and recovery • proposed v0.1

## Settings contract

Read one consumer `eval.config.yaml` with a safe YAML loader restricted to JSON-compatible scalars, mappings and lists. Reject tags, aliases, merges, duplicate keys, unknown keys, interpolation and nonfinite values. Config paths are relative to its directory. No implicit discovery above it. Lower layers must parse successfully. Override defaults with file values, then documented environment variables, then explicit flags. Merge by field, replace lists, reject null. Parse environment integers in base 10. Validate cross-field constraints after resolution.

```yaml
schema_version: 1
dataset: {dataset_id: refunds, version: 1, path: datasets/regressions.jsonl}
application:
  application_id: support
  revision: a1
  mode: recorded
  path: .local/refunds.jsonl
execution:
  concurrency: 5
  application_timeout_s: 60
  evaluator_timeout_s: 10
  max_retries: 2
  initial_delay_s: 1
  max_response_bytes: 5000000
  repetitions: 1
  fail_fast: false
release_policy:
  block_critical_regressions: true
  block_new_critical_failures: true
  require_complete_results: true
```

| Path | Type and bounds | Default / override |
| --- | --- | --- |
| schema_version, dataset, application | Required 1, [descriptor](DATA_MODELS.md), [source](../specifications/ADAPTER_SPEC.md) | File only |
| application.max_attempt_micro_usd | Integer 0–9007199254740991 USD millionths per live attempt, including failed or repeated calls | Absent means unknown. Required for command/http with execution.max_cost_micro_usd. Forbidden for recorded. |
| execution.concurrency | integer 1–64 | 5, LLM_EVAL_CONCURRENCY, --concurrency |
| execution.application_timeout_s, evaluator_timeout_s | integer 1–3600 each | 60, 10 respectively |
| execution.max_retries, initial_delay_s | integer 0–5, integer 1–60 | 2, 1 |
| execution.max_response_bytes | integer 1–5000000 | 5000000 decimal bytes |
| execution.repetitions | integer 1–100 | 1, LLM_EVAL_REPETITIONS, --repetitions |
| execution.critical_cases | repetitions and minimum_success_rate | Inherit count and require 1.0 unless set. Rate in (0,1]. |
| execution.fail_fast | boolean | false |
| execution.max_calls, max_elapsed_s, max_cost_micro_usd | optional positive integers | No additional cap when absent. Attempts, timeouts and plan size still bounded. |
| evaluators | map of trusted custom bindings keyed by ID | empty |
| release_policy | [policy fields](../specifications/REGRESSION_SPEC.md) | documented guards and thresholds |

Only display options may vary on resume. Credentials resolve separately under the [trust rules](THREAT_MODEL.md). A configured live cost cap requires a trusted maximum per attempt and actual usage reporting. Reject unsafe plans before dispatch.

The [protected CI gate](THREAT_MODEL.md#protected-ci-gate) takes precedence
over local resolution. No flag, environment or candidate file may override
its pinned values. Trust registry settings are never part of project YAML.

```yaml
application:
  application_id: support
  revision: a2
  mode: http
  url: https://support.example.test/evaluate
  max_attempt_micro_usd: 25000
execution:
  max_cost_micro_usd: 100000
```

This reserves at most USD 0.025 per attempt against USD 0.10 total.
A trusted nonbillable command can declare `max_attempt_micro_usd: 0`
and must return zero usage. Reject booleans, strings, fractions, negatives,
null, unapproved zero or a missing required ceiling with exit 2. With no
cap and no ceiling, retain unknown charges as unknown. Never infer zero.
Include the ceiling in the application grant and resume digest. Exceeding
a declared ceiling is a budget incident (4) even if total spend is lower.

## Orchestration

```mermaid
sequenceDiagram
  participant CLI
  participant Plan
  participant Worker
  participant DB
  participant App
  participant Check
  CLI->>Plan: Resolve and stage all validated records
  Plan->>DB: Freeze ordered plan
  loop bounded case repetition
    Worker->>DB: Reserve attempt before dispatch
    Worker->>App: Invoke with deadline
    App-->>Worker: ApplicationResult
    Worker->>DB: Settle attempt and charge
    Worker->>Check: Resolve and evaluate each check
    Check-->>Worker: Terminal evidence
    Worker->>DB: Commit results and checkpoint together
  end
  CLI->>DB: Read ordered snapshot
  CLI->>CLI: Compare, apply policy, render
```

Proposed boundaries: `plan(settings, records) → PlanRef`, `execute(plan, source, registry, history, clock) → RunRef`, `compare(reference, snapshot, policy) → Decision` and `render(decision, format) → output`. Return typed errors with stage, safe code, retryability and subject ID. Planning errors stop before external calls. Missing recorded rows produce missing evidence. Do not treat absent data as an application response.

1. Stream the dataset into private staging, index IDs and offsets on disk, verify all checks and configured sources, freeze digests and atomically publish a ready plan. Remove failed staging. Seek by ordinal and revalidate record hashes against the frozen plan. Never execute changed bytes.
2. Use [bounded asyncio queues](https://docs.python.org/3.11/library/asyncio-queue.html) with C workers, input and writer queue capacities 2C each. Stream work in dataset then repetition order. One shared semaphore of C covers active application calls and custom subprocesses combined. Each worker holds at most one permit and runs checks sequentially. Release permits before backoff. No per-dataset task list. Run bounded CPU work off the event loop with at most C threads. Restrict algorithms as in the [threat model](THREAT_MODEL.md).
3. Application invocation is shared by all checks of a repetition. Repeat independently even after a quality failure. Application timeout/error fans out TIMEOUT/ERROR to dependent checks. Missing output leads to SKIPPED with missing_output. Persist terminal check rows in one transaction for the whole repetition. A failed requirement is completed work.
4. Render by case ordinal, check ordinal and repetition index regardless of scheduling. Stream reports from ordered queries. With fail_fast enabled stop admission on the first committed FAIL, ERROR or TIMEOUT, drain active work and mark undispatched work missing. This may leave incomplete evidence. Never infer a successful decision from the prefix.

## Attempts and budgets

```text
for number in 1 .. 1 + max_retries:
    acquire shared slot and recheck cancellation
    atomically reserve call, charge ceiling and remaining time allowance
    persist running intent before sending
    invoke with min(per-attempt timeout, remaining run time)
    settle charge, outcome and elapsed time durably, release slot
    if final or unsafe to repeat or last attempt: return outcome
    sleep uniform(0, initial_delay_s * 2**(number - 1)) within deadline
```

Only live application calls retry. Require a trusted replay-safe declaration and a transient failure per [adapter rules](../specifications/ADAPTER_SPEC.md). Reuse the logical idempotency key across attempts. Each repetition gets its own key. Never retry quality failures, malformed responses, evaluator faults or unknown side effects automatically.

If delivery is uncertain or a budgeted attempt has no final charge,
persist the uncertain checkpoint and interrupt before retrying. Preserve
the reservation. A transient transport classification alone cannot clear
this hold. Use the operator procedure below.

Count all live application attempts against max_calls, including retries. Custom programs must be local, deterministic and nonbillable. Sum actual charges across attempts including failed calls. Hold the ceiling for unknown charges. Reject new dispatch when spent + outstanding + new reservation exceeds the cap. A provider overrun stops work and records an incident. Estimates cannot guarantee remote billing. Charge recorded replay zero new spend. Historical quality comparisons use reported measurements. Exhaustion means a limit prevented required work or was breached, not mere equality after completion.

Use monotonic active wall time including retry waits. Persist elapsed time at transitions and at least once per second while running. Reserve the next time slice before use and charge any ambiguous slice on crash. Exclude downtime. Bound waits by the remaining allowance and cancel in-flight calls on expiry. Never reset cumulative budgets on resume.

## Recovery

```mermaid
stateDiagram-v2
  [*] --> ready
  ready --> running
  running --> complete
  running --> interrupted
  running --> exhausted
  running --> error
  interrupted --> running: compatible and reconciled
  interrupted --> interrupted: refuse unsafe resume
  interrupted --> abandoned: operator closes run
  abandoned --> [*]
```

A complete run has terminal evidence for every planned unit. The release decision can still be ERROR or INCONCLUSIVE. Exhausted, fail-fast stopped (error state) and corrupt runs require a new run. A crash leaves a stale running marker. After exclusive acquisition convert it to interrupted and reconcile the ledger. On interrupt stop admission, allow up to five seconds within the budget to drain, terminate children, settle known charges and persist interrupted state before exit.

- The checkpoint unit is (run, case, repetition), including all its checks. Commit results, completion marker and completed count together under the current generation. A lost acknowledgement is resolved by rereading the unique key. Do not store raw application responses.
- Rebuild and compare [identity digests](DATA_MODELS.md) before any external work. Missing, corrupt, changed or conflicting state refuses resume with exit 3. Invalid supplied settings exit 2. Never reconstruct completed evidence from summary counts.
- Skip complete units. Release reservations with no running intent. Replay uncommitted recorded units from unchanged saved evidence. For live units with running intent and no committed result, apply the procedure below, even if billing was settled before the crash.
- Custom checks of an uncommitted unit may repeat. Require side-effect-free bindings. Local transactional uniqueness cannot guarantee exactly-once remote execution. See [persistence](DATA_MODELS.md) for concurrent writer and migration rules.

## Operator reconciliation

On opening an interrupted live run, list uncertain units with run, case,
repetition, operation ID, attempt number and reservation. Stop before any
new calls (3). The operator checks the provider's authoritative execution
and billing records by operation ID. Never infer non-delivery from a timeout
or missing log. An acknowledged remote success alone cannot reconstruct a
lost application output.

Use the existing local `run --resume RUN` entry point. A trusted operator
places a [resolution record](DATA_MODELS.md#resolution-records) in the
owner-controlled directory alongside the trust registry under
`resolutions/<run_id>/<resolution_id>.json`. Validate IDs before path use.
No automatic provider lookup, arbitrary SQL edits, candidate-supplied
receipts or CI reconciliation. Process records in ID order under exclusive
ownership. Require the original workspace, plan, attempt and operation.

| Verified outcome | Supported disposition | Charge and execution |
| --- | --- | --- |
| Provider confirms no execution and final charge | retry | Settle verified amount, including explicit zero. Require remaining allowance, approved replay safety and a valid original idempotency contract. Otherwise abandon. |
| Executed, output lost, final charge known | retry | Keep actual charge. Require an approved replay-safe contract and still-valid deduplication for the same operation ID. Otherwise hold or abandon. |
| Outcome or final charge uncertain | hold (default) | Preserve the outstanding reservation or unknown liability, block further dispatch and exit 3 pending evidence. |
| Operator elects to stop | abandon | Close the entire run permanently, preserve history and outstanding liabilities. No approval or further execution. |

Settle each attempt exactly once by moving the reservation to actual spend,
never adding both. Preserve known charges on every path. Unknown liabilities
remain visible after abandonment. Allow a later verified settlement only,
without reopening the run. An overrun stops work with exit 4. Never refund
attempt counts or elapsed time after running intent. Reissue under the same
operation ID with a new attempt number and fresh reservation only after all
uncertainties clear and identity, trust, remaining time, retry and spend
checks pass. Unresolved units stay interrupted if no safe retry is possible.
Reconciliation cannot fabricate PASS, substitute recorded evidence or
change modes. Starting another run requires a separate operator decision
about possible duplicate effects and outstanding spend.
