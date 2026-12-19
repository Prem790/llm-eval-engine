# Release acceptance • proposed v0.1

These are specifications for future fixtures. Start with an explicitly approved immutable reference, one check per case, N=1 and default guards unless overridden. Assert [decisions](../specifications/REGRESSION_SPEC.md) in JSON, text and process exit. Preserve fixture identity, ordered evidence and sanitised reports for review.

| ID | Setup and action | Required result |
| --- | --- | --- |
| A1 | Use the A2 reference with a corrected five-pass candidate. Enable minimum_pass_rate 0.95. | PASS / 0. Two fixes, no regressions, rate 1. |
| A2 | Use the table below with only default guards. | FAIL / 1 solely from the critical regression. Show the exact pair despite aggregate improvement. |
| A3 | Required custom evaluator exits nonzero after printing a success body. | ERROR / 3. process_error, no score, no automatic approval. |
| A4 | Change the sole evaluator version and expectation. | Incompatible evaluator, zero paired keys, INCONCLUSIVE / 3. No fake regression or numerical quality drop. |
| A5 | Interrupt a recorded run with 750 committed single-check units of 1,000 and no other committed rows. Resume with identical inputs. | Initial interruption 3. Preserve 750 results and run identity, execute remaining 250, finish with exactly 1,000 unique results. All-pass gated replay returns 0. Changing revision before resume instead refuses with 3 before dispatch. |
| A6 | Remove one required saved output while retaining its planned case. | Missing result, INCONCLUSIVE / 3 even with relaxed completeness. No fallback network call. |
| A7 | Set max_calls to 1 with two required live stub calls, C=1. | Second call prevented, budget_exceeded, ERROR / 4. Preserve first result. |
| A8 | Duplicate a case ID on the last line. | Validation failure / 2. No application calls or partial published plan. |
| A9 | Start a separate HTTP-only run against a trusted local stub. Interrupt after POST delivery before receiving a receipt. | ERROR / 3 on uncertain resume. No automatic resend. See live paths below. |
| A10 | Add a failing critical check to a critical case with one stable passing check. Repeat with a new critical case. | FAIL / 1, new_critical_failure. Paired rate 1, drop 0, regressions 0, new_critical_failures 1. |
| A11 | Replace a granted binary, expire a grant or change the approved HTTP path. | ERROR / 3 before invocation. Fresh external approval required. |
| A12 | In protected CI supply a candidate baseline and disable both guards in candidate YAML. Then corrupt the protected bundle separately. | Candidate files cannot change the A2 verdict (1). Substitution of protected inputs gives ERROR / 3 before calls. |
| A13 | Set max_cost_micro_usd to 40000 and application.max_attempt_micro_usd to 25000. First live call spends 20000. | Next 25000 reservation denied, exit 4. Omitted required ceiling instead fails validation (2). |
| A14 | Attempt competing baseline replacements and approval of altered evidence. | Reject stale or tampered approvals with exit 3. Preserve the active approved snapshot and every archived version. |

## A2 • Critical failure hidden by the aggregate

| Case / check | Severity | Reference | Candidate |
| --- | --- | --- | --- |
| orders / via_queue | critical | PASS | FAIL |
| schema / structure | normal | PASS | PASS |
| render / valid | normal | PASS | PASS |
| components / consistent | normal | FAIL | PASS |
| sequence / consistent | normal | FAIL | PASS |

Reference 3/5, candidate 4/5. Quality drop −0.20. Two stable passes, two fixes and one regression. HTTP success and valid rendering cannot satisfy the queue check. For precedence, add an independent required timeout and expect ERROR / 3 with the critical failure still listed.

## Independent support example

Use the [refund case](../architecture/DATA_MODELS.md) and [recorded source](../specifications/ADAPTER_SPEC.md). A review establishes that a request after 30 days requires denial. Approve a1 returning `"deny"` for day 45. Replay a2 with the same input and `"approve"`. Expect late/policy regression, FAIL / 1. A corrected recording returning `"deny"` restores PASS / 0. For a five-case replay use late, within_window, receipt, duplicate and currency as one-check cases with the A2 severity and outcomes in row order. Require zero live calls. No diagram-specific imports or credentials are needed.

## A5 • Recorded recovery only

Read the same frozen JSONL file. An interrupted uncommitted read repeats
locally. If unit 751 committed before acknowledgement loss, only 249
remain. Changed file digest, revision, sampling or corrupt checkpoint
stops recovery before new work. Assert zero network calls and live spend.

## A9 • HTTP recovery only

Use independent HTTP runs for each variant, each with a 25000 ceiling and
100000 run budget. Never switch to recorded inputs during recovery.

- With replay_safe false and unknown outcome, hold 25000, send nothing
  and return 3. Abandon permanently, then settle a verified 8000 charge
  once. Repeating the receipt never charges again or reopens the run.
- With replay_safe true from initial dispatch, verified execution costing
  8000 and valid deduplication, settle 8000, reserve a fresh 25000 and
  retry under the same operation ID and next attempt number. A zero-cost
  replay leaves 8000 spent. An all-pass gated run exits 0.
- Confirmed non-delivery with verified zero charge releases the reservation.
  Reissue only under the approved retry conditions. Expired deduplication,
  changed grant or conflicting receipts stop execution. CI cannot resolve
  an uncertain call from a candidate-supplied receipt.

## A10 • Guard boundaries

Disable only block_new_critical_failures in a reviewed local policy. With
the same stable pair, expect PASS / 0 and count 1. A2 still fails. A new
normal failure or passing critical addition preserves the stable-only
fixture's paired pass rate, quality, regression count and new critical
failure count. Adding a check to the sole paired case excludes that case
from cost and latency comparisons, leaving both deltas undefined. Adding
a separate candidate-only case leaves the resource population intact. A new critical
timeout alone yields ERROR / 3. A missing sample yields INCONCLUSIVE / 3.
With no paired keys and a valid matching reference, an enabled known new
critical failure takes precedence over empty K (1). If another required
check crashes, preserve the critical reason and return ERROR / 3.

## A14 Baseline approval

Follow the [approval contract](../specifications/REGRESSION_SPEC.md#approval).

1. Two reviewers independently prepare replacements against approved ID B1.
   Publish the first with its reviewed digest and expected ID B1. Expect
   exit 0, a new active ID B2 and an unchanged B1 archive.
2. Submit the second replacement still expecting B1. Expect exit 3.
3. Review a fresh replacement against B2, then alter its evidence before
   submitting the original reviewed digest. Expect exit 3.
4. After each rejection, verify B2 remains active and both archives remain
   byte-for-byte unchanged. In a separate fixture remove the active pointer.
   Verify both archives survive and neither is automatically promoted.
