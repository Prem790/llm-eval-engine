# Decision log

| ID | Status | Choice and trade-off |
| --- | --- | --- |
| 001 | Adopted in M1 | Use one Python src package and standard-library CLI. Adding a workspace can wait for a second package. |
| 002 | Adopted in M1 | Keep the existing GitHub slug and use eval in code. A repository rename would require updating remotes. |
| 003 | Proposed for M2 | Use local JSONL cases and YAML settings. Git review is easy, collaborative editing will require more work. |
| 004 | Proposed for M2 | Run trusted application adapters in the consumer environment. This avoids uploading code but requires explicit timeouts and a versioned contract. |
| 005 | Proposed | MIT for permissive reuse. Owner to select licence before distribution. |

For substantial changes add an ADR under docs/decisions with context, alternatives, choice, consequences and a revisit condition. Link it here. Preserve superseded records.
