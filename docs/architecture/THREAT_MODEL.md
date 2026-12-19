# Threat model • proposed v0.1

Assets include credentials, source data, approved evidence, local files, compute budget and release integrity. Treat traces, datasets, remote responses, reports and pull requests as hostile. Trust only reviewed workspace settings, installed binaries and the local account. Validation cannot protect a compromised host. See [public disclosure policy](../../SECURITY.md).

| Boundary and attack | Required control | Residual risk / response |
| --- | --- | --- |
| Production data and prompt injection | Accept pre-sanitised inputs. Allowlist persisted fields, redact before staging, reject secrets and require review before promotion. Never interpret content as instructions. | Detection is imperfect. Use synthetic fixtures, restrict local file permissions, purge and rotate on exposure. |
| YAML tags, object construction, duplicate keys | Safe restricted loader, bounded decoder and strict [models](DATA_MODELS.md). No pickle, eval, template execution or remote schema fetch. | Reject entire invalid plan with safe location. |
| Untrusted repository settings | Require an external trust decision for executable or network settings, bound to the reviewed config and executable fingerprints. No self-approval in YAML. | Refuse changed bindings. Trusted code retains account privileges. |
| Shell injection and credentials | Fixed executable path, argv array and JSON stdin. No shell, batch wrappers or inherited secrets. Explicit environment allowlist. | Process isolation is no sandbox. Run as a low-privilege user. |
| Traversal, links and file substitution | Resolve within workspace, reject absolute data paths, parent escapes, device paths, symlinks and junctions. Recheck opened file identity, use exclusive temp files and same-directory atomic replacement. | Fail closed on unsafe platforms. Restrict concurrent workspace edits. |
| SSRF, rebinding and redirects | Trusted exact HTTPS origin and path, validate all resolved addresses and connected peer, deny loopback, private, link-local and metadata destinations by default. Disable proxy inheritance and redirects. | Local integration tests use explicitly trusted loopback only. Restrict egress externally. |
| SQL injection and tampering | Static statements, parameters, foreign keys, bounded busy waits, protected directories and immutable reference digests. | Hashes alone cannot defeat malicious replacement. Protect approved files with repository review. |
| Resource exhaustion | Apply the limits below before allocation. Bound queues, subprocess lifetime and both output streams. Kill on overflow. | OS limits needed for trusted but faulty children. |
| Supply chain and external PRs | Review lock changes, restrict workflow permissions, keep secrets out of untrusted jobs. Run only offline synthetic fixtures there. Never execute PR-controlled adapters with privileged credentials. | Separate trusted live experiments from PR verification. |

## Proposed parser and runtime limits

Limit YAML and individual dataset records to 1 MB, JSON trace documents and individual JSONL traces to 5 MB, nesting to 32, checks to 64 per case and total planned check repetitions to 1,000,000. MB means 1,000,000 bytes. Stream larger JSONL files with a 1 GB file ceiling. Reject overflows before dispatch. Limit reasons to 512 characters, optional metadata to 4 KB of approved scalar fields. Strip terminal control sequences and sensitive values from all output. Treat stderr as sensitive and expose only safe diagnostics.

For regex require a linear-time engine with bounded compilation, 1 KiB patterns and 64 KiB subjects. Reject backreferences and lookaround. Disable the kind if safe support is unavailable. A thread timeout alone cannot stop runaway backtracking. Restrict schema validation to the [bounded subset](../specifications/EVALUATION_SPEC.md). Keep per-attempt byte counts while streaming. Apply deadlines to reads, writes and process cleanup.

Store credentials by reference only. Configuration validation may inspect declarations offline without importing or executing programs. No encryption-at-rest guarantee is made for local SQLite or backups.

## External trust registry

Use a versioned UTF-8 JSON file outside the checkout. Local defaults are
`%LOCALAPPDATA%/llm-eval-engine/trust.json` on Windows and
`~/.config/llm-eval-engine/trust.json` on Linux and macOS. Derive the
user directory from the trusted launch context. No project, CLI or child
override. Require a regular file and private parent directory with owner-only
write access (POSIX 0700/0600 or equivalent Windows ACL). Reject linked
paths, unexpected owners and untrusted writers. CI uses an administrator-
provisioned read-only registry instead. Never put credentials in this file.

| Required field | Meaning |
| --- | --- |
| schema_version, grants | Integer 1 and a list of grants, unique by workspace_id, kind and binding_id |
| workspace_id | Digest of the canonical workspace root, or protected repository ID and environment in CI |
| binding_id, kind | Application ID or evaluator binding ID and command, custom or http |
| descriptor, digest | Reviewed effective binding and its SHA-256 digest under the [canonical identity rules](DATA_MODELS.md) with domain trust |
| approval_ref, approved_at, expires_at | Opaque approval ID and UTC times. Require approved_at ≤ now < expires_at. |

For command and custom grants include resolved executable and entry-point
paths, their content hashes, locked dependency or immutable runtime image
digest, revision, fixed argv, cwd, environment names and allowed parameter
schema. Require immutable reviewed code and dependency roots. For HTTP
include exact normalized HTTPS scheme, ASCII host, port, path, POST,
credential reference and permitted address ranges. Reject query strings,
fragments, wildcards and ambiguous URL encodings. Recheck DNS and peer
against the grant on every connection. Loopback exceptions require a
dedicated local fixture grant. All application grants include replay safety,
measurement identity and billing ceiling when configured.

1. A maintainer reviews resolved settings, code and destinations outside the
   candidate checkout. Independently compute the descriptor digest and
   publish the grant by atomic replacement in the trusted user directory
   or protected CI configuration. No automatic first-use enrolment.
2. Resolve every requested binding against its grant before execution and
   resume. Recheck before each dispatch, including retries. Missing, expired,
   revoked or mismatched grants deny execution. Remove a grant to revoke it.
   Changed code, runtime, arguments, destination or other bound settings
   need fresh approval. Rotate secret values separately.
3. Invalid declarations fail validation (2). Missing authority or runtime
   drift fails closed (ERROR / 3), stops further dispatch and records only
   safe IDs. In-flight effects may still require reconciliation. Pure
   recorded runs using only built-ins need no executable grants.

## Protected CI gate

The release owner publishes an immutable bundle from a reviewed protected
base revision or access-controlled artifact store. An independently protected
workflow pins its digest and the trusted engine version. The bundle contains
the approved baseline ID and evidence digest plus snapshot, resolved
release policy, required case/check definitions and severities, evaluator
bindings, sampling and execution limits, and the trust registry reference
and digest. Store it read-only outside the candidate tree. No PR-controlled
workflow, cache, environment variable or argument selects these sources.

- Use a fresh gate workspace. Verify the pinned manifest and all member
  hashes before parsing candidate data, dispatching or reading secrets.
  Pin the same authority on compare and resume. Record bundle, policy,
  baseline and candidate revision digests in the run and report.
- The protected plan supplies required checks. Run them even if absent from
  the PR. Reject attempts to change their severity, expectations, evaluator
  or sampling. Only separately reviewed additions can extend that plan.
  Candidate settings and baseline files have no authority. Reject explicit
  attempts to override protected values. Changes to requirements or approval
  must pass a separate protected review before becoming effective.
- Missing, stale, substituted or unverifiable gate inputs yield ERROR / 3
  before spend. Never fall back to repository defaults or mark the gate
  optional. Only a successful protected check bound to the exact candidate
  revision may authorise release. PR-produced reports and self-reported
  success are advisory. Use independently captured candidate evidence.
- Separate unprivileged PR verification from the release gate. Never execute
  candidate code in the privileged job. Use protected offline fixtures or
  an independently deployed, isolated endpoint with a reviewed grant.
  Disable approval, trust edits and reconciliation in CI. See
  [GitHub Actions secure use](https://docs.github.com/en/actions/reference/security/secure-use).
