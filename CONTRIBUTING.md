# Contributing

Start with the [code map](CODEBASE.md) and [developer workflow](WORKFLOWS.md).

## Development

1. Create a focused branch.
2. Follow [the setup workflow](WORKFLOWS.md) and install from the reviewed lock.
3. Implement one coherent change.
4. Add relevant automated tests.
5. Follow the verification sequence in WORKFLOWS.md, including the build and audit.
6. Update documentation and the code map.
7. Submit a pull request explaining the change.

## Branch conventions

- feat/ for new functionality
- fix/ for bug fixes
- refactor/ for internal restructuring
- docs/ for documentation
- test/ for test improvements
- chore/ for maintenance

Use Conventional Commits.

## Engineering expectations

Keep domain logic independent of infrastructure.
Preserve public contracts unless a breaking change is documented.
Use synthetic or sanitised fixtures.
Default tests must work without paid model calls.
Report skipped checks and limitations in the pull request. Use the private
reporting process in SECURITY.md for suspected vulnerabilities.
