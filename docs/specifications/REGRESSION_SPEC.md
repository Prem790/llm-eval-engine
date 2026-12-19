# Regression and release policy • proposed v0.1

## Approval

```mermaid
flowchart LR
  A[Completed ungated run] --> B{All required evidence valid?}
  B -->|no| X[Refuse approval]
  B -->|yes| C[Review failures and digest]
  C --> D{Explicit approval?}
  D -->|yes| E[Create immutable version]
  D -->|no| X
  E --> F[Atomically switch approved reference]
```

A reference may document known quality failures. Require complete PASS/FAIL samples, full plan, supported schema and sanitised evidence. The reviewer approves a specific evidence digest with an opaque approval reference and UTC timestamp. Validate under the exclusive workspace lock. Create a new unique baseline_id and increasing version under `baselines/versions/` using exclusive creation. Flush and validate before publishing `baselines/approved.json` as a same-directory atomic replacement containing the approved snapshot. Require explicit expected previous ID for replacement. A stale expectation fails closed. Never overwrite archived versions. After a crash keep the previous valid pointer or the new complete one. Unreferenced archives require review. Rebuild SQLite approval index from validated files. Pin selected version and digest at run start. Neither CI nor evaluation auto-approves anything.

In CI resolve the approved snapshot and effective policy exclusively from
the [protected gate bundle](../architecture/THREAT_MODEL.md#protected-ci-gate).
Verify authority first. Unavailable protected inputs are an operational
error (3). The missing-reference INCONCLUSIVE rule applies to ordinary
local lookup after any authority checks.

## From samples to pairs

Group by (case_id, evaluator_id). Require the planned set of distinct repetition indices 1..N. Each repetition measures a separate application sample. Retries only settle a single sample. For each side, ERROR or TIMEOUT gives E (execution error), otherwise any absent or SKIPPED result gives M (missing). Otherwise success rate = PASS samples / N. Aggregate P when rate ≥ minimum_success_rate, F otherwise. Count errors and missing evidence separately even when one dominates. Never reduce N to the observed count.

```yaml
execution:
  repetitions: 1
  critical_cases:
    repetitions: 5
    minimum_success_rate: 0.80
```

Four passes and one failure meet this threshold. Three passes fail. Four passes and a timeout give E. One absent sample gives M. Five repetitions with two retries permit at most 15 application attempts for that case. The shared concurrency and budget still apply.

```mermaid
flowchart TD
  U[Union of planned keys] --> A{Both planned?}
  A -->|no| B[New or removed]
  A -->|yes| C{Compatible fingerprints and sampling?}
  C -->|no| D[Incompatible]
  C -->|yes| E[Aggregate both sides]
  E --> F[Classify pair]
  F --> G[Calculate paired metrics]
  G --> H[Apply guards and thresholds]
```

Use [identity rules](../architecture/DATA_MODELS.md). Require matching dataset_id, application_id and supported schema. Different dataset versions alone are allowed. A missing or incompatible requested reference gives INCONCLUSIVE without paired metrics. Invalid or tampered evidence gives ERROR. An ungated collection run makes no release decision.

```text
for key in sorted union of planned keys:
    absent in reference plan → new test
    absent in candidate plan → removed test
    changed case fingerprint or sampling count/threshold → incompatible test
    changed check fingerprint → incompatible evaluator
    otherwise → matrix[reference aggregate, candidate aggregate]
```

A missing result for a planned key is never a removed test. ID changes produce removal and addition. New checks within a case follow the same key rule. Preserve secondary reasons and scan all candidate evidence for execution errors and gaps independently of pairing. A generator revision may change. A validator revision requires a fresh reference under the changed criteria. Recorded and live content checks may pair when the output represents the declared revision. Require equivalent units and measurement boundaries for latency/cost checks and resource comparisons. Otherwise mark those checks incompatible and resource deltas unavailable.

| Reference ↓ / Candidate → | P | F | M | E |
| --- | --- | --- | --- | --- |
| P | Stable pass | Regression | Missing result | Execution error |
| F | Fixed failure | Persistent failure | Missing result | Execution error |
| M | Missing result | Missing result | Missing result | Execution error |
| E | Execution error | Execution error | Execution error | Execution error |

A case passes when all its checks aggregate P. It fails if complete with any F. Otherwise report incomplete. Show case totals separately from check metrics.

## Metric definitions

Let K be the common compatible keys with P/F on both sides. Use the same K for each side. Expose counts for planned, paired, excluded by reason and new keys. No weighting by severity, retries or repetition count across keys. Never include new tests in paired rates. Show their standalone outcomes separately.

| Metric | Calculation |
| --- | --- |
| Pass rate | Count of P in K divided by size of K. Standalone candidate rate uses all its complete keys with coverage separately labelled. |
| Quality | Arithmetic mean over K of each key's mean repetition score. This preserves a 4/5 reliability difference even when aggregate P. |
| Quality drop | Reference quality minus candidate quality in absolute points. Negative indicates improvement. |
| Regression / fix counts | Number of P→F / F→P keys. A critical regression is P→F with critical case severity. |
| Cost or latency mean | For distinct case IDs represented in K with unchanged full check sets and comparable measurements, take each case's mean over its N application samples, then the unweighted mean across cases. Never multiply application charges by check count. |
| Relative increase | (candidate mean − reference mean) / reference mean for the same population. Zero to zero is 0. Zero to positive exceeds any finite limit, encoded as unavailable numeric value with reason unbounded_increase and an explicit failed guard. |

If an eligible case lacks required measurements on either side, the corresponding delta is unavailable. Empty populations have undefined metrics. Report exclusions. Compare exact integer ratios by cross multiplication against decimal thresholds. Display rates rounded half-even to four decimals only after decisions. Total run spend includes all live attempts even outside K.

## Policy and precedence

```yaml
release_policy:
  minimum_pass_rate: 0.95
  maximum_quality_drop: 0.02
  maximum_cost_increase: 0.15
  maximum_latency_increase: 0.20
  block_critical_regressions: true
  block_new_critical_failures: true
  require_complete_results: true
```

Numbers illustrate optional gates, disabled when absent. First two in [0,1], increases finite ≥0. All three booleans default true. Minimum compares candidate paired rate using ≥. Maxima use ≤. A new pass cannot offset a regression. A noncritical regression blocks only through configured gates.

For a valid reference with the same dataset and application IDs, collect
candidate-only planned keys, including checks added to existing cases.
Independently count keys with candidate severity critical and aggregate F
as `new_critical_failures`. When `block_new_critical_failures` is true,
any such key yields `new_critical_failure` with case and evaluator IDs.
Use the same repetition threshold as for paired checks. Exclude every new
key from K, paired pass rate, quality and regression/fix counts. Adding a
check to an existing case also excludes that case from cost and latency
comparisons because its full check set changed. Disabling this
guard leaves the count visible and preserves the existing regression guard.
Missing, skipped or errored new checks follow normal evidence rules.
Changed versions of existing keys are incompatible, not new. Never infer
new keys from a missing or unrelated reference.

Collect all reasons. Select the first applicable row. A release passes only on PASS.

| Priority | Condition | Decision | CLI |
| --- | --- | --- | --- |
| 1 | Invalid command, settings or dataset before execution | No decision | 2 |
| 2 | Budget prevented completion or was exceeded | ERROR with budget_exceeded | 4 |
| 3 | Required execution fault, timeout, corrupt evidence or internal failure | ERROR | 3 |
| 4 | Enabled critical regression or new critical failure guard violated, or any determinable violated threshold | FAIL | 1 |
| 5 | Missing required output, interrupted run, no K, missing requested reference or undefined enabled metric | INCONCLUSIVE | 3 |
| 6 | Removed or incompatible keys with require_complete_results true | INCONCLUSIVE | 3 |
| 7 | All applicable gates met | PASS | 0 |

When completeness is relaxed, allow explicitly reported structural exclusions only if K remains nonempty. Missing required samples never qualify. A known critical violation still blocks even when ERROR takes exit precedence. Both guards precede empty K and missing evidence. Report both causes when both fire. Never present a partial rate as full coverage. See [CLI reporting](CLI_SPEC.md).
