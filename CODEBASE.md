# Code map

Start with pyproject.toml. Installing the distribution creates the llm-eval executable. It calls main in cli.py, which parses options and reads the installed version. Tests start a separate process in a temporary directory so source imports cannot conceal a broken installation.

| Path | Responsibility |
| --- | --- |
| src/ | Installable Python source |
| src/llm_eval/ | Public Python package |
| src/llm_eval/__init__.py | Marks the import package without starting services |
| src/llm_eval/cli.py | Command parsing, help and version output |
| tests/ | Offline verification |
| tests/test_cli.py | Installed command and invalid argument handling |
| pyproject.toml | Package metadata, executable registration, build and quality configuration |
| .github/workflows/ | GitHub automation |
| .github/workflows/ci.yml | Windows and Linux install, lint, typing, testing, build and audit |
| .editorconfig | Editor whitespace defaults |
| .gitattributes | Stable line endings across operating systems |
| .gitignore | Exclude private data, environments and generated files |
| README.md | Entry point, current limitations and quick start |
| AGENTS.md | Engineering conventions for coding assistants |
| PROJECT.md | Scope, terminology and ownership boundaries |
| MEMORY.md | Current state, blockers and next task |
| DECISIONS.md | Choices, alternatives and proposed licence |
| ROADMAP.md | Milestones and first demonstration |
| WORKFLOWS.md | Development, checks, troubleshooting and release boundaries |
| CODEBASE.md | This inventory and execution walkthrough |
| docs/ | Supporting design and research material |
| docs/research.md | M0 evidence and product hypotheses |
