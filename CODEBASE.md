# Code map

Start with pyproject.toml. Hatchling packages src/llm_eval. Installation creates the llm-eval executable. It calls main in cli.py, which reads the distribution version and parses arguments. With no arguments it prints help and returns zero. argparse exits successfully for --help and --version and exits with code 2 for an unknown option.

| Path | Responsibility |
| --- | --- |
| src/ | Installable Python source |
| src/llm_eval/ | Public Python package |
| src/llm_eval/__init__.py | Marks the import package without starting services |
| src/llm_eval/cli.py | Command parsing, help and version output |
| tests/ | Offline verification |
| tests/test_cli.py | Calls main directly for default help. Runs the installed executable from temporary directories for explicit help, version and invalid options. |
| pyproject.toml | Package metadata, executable registration, build and quality configuration |
| .github/workflows/ | GitHub automation |
| .github/workflows/ci.yml | Windows and Linux install, lint, typing, testing, build and audit |
| .editorconfig | Editor whitespace defaults |
| .gitattributes | Stable line endings across operating systems |
| .gitignore | Exclude private data, environments and generated files |
| README.md | Entry point, current limitations and quick start |
| LICENSE | MIT licence and copyright notice included in distribution archives |
| WORKFLOWS.md | Development, checks, troubleshooting and release boundaries |
| CODEBASE.md | This inventory and execution walkthrough |

## Repository maintenance

| File | Responsibility |
| --- | --- |
| CONTRIBUTING.md | Contributor workflow and engineering expectations |
| SECURITY.md | Vulnerability reporting and security standards |
| CHANGELOG.md | User-facing release history |
| .pre-commit-config.yaml | Local automated quality checks |
| .github/PULL_REQUEST_TEMPLATE.md | Standard pull request checklist |
| .github/dependabot.yml | Scheduled dependency update proposals |
| uv.lock | Records resolved dependency versions and hashes for locked sync and export |

CI installs the distribution non-editably on each platform. The commands in
WORKFLOWS.md use that environment for quality checks and tests. The audit
reads the exported dependency list from ignored .local-deps.txt. Generated
packages in dist/ and local coverage data are also ignored.

## Proposed design documentation

The [documentation index](docs/README.md) maps each specification and
decision record to its responsibility. These files describe future behaviour.

| Directory | Responsibility |
| --- | --- |
| docs/product/ | Requirements and scope |
| docs/architecture/ | Component boundaries, execution budgets, operator reconciliation, data contracts, external trust and protected CI inputs |
| docs/architecture/decisions/ | Architecture decisions, alternatives and review triggers |
| docs/specifications/ | Adapter, evaluator, comparison and CLI contracts |
| docs/testing/ | Requirements traceability, target workloads, policy guards and separate recorded and HTTP recovery fixtures |
| docs/integrations/ | Consumer examples and ownership boundaries |
