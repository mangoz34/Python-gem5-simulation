# Contributing

Create a branch from `main` for each focused change. Run the checks in the [README](README.md#development) and summarize the inputs you verified in the pull request.

Use `type(scope): short imperative summary` for new commits. Omit the scope for repository-wide changes.

| Type | Example |
| --- | --- |
| `feat` | `feat(results): add CSV export` |
| `fix` | `fix(results): handle a missing L3 cache` |
| `refactor` | `refactor(results): isolate statistics parsing` |
| `docs` | `docs: explain the archived experiment configurations` |
| `test` | `test(results): cover interrupted statistics dumps` |
| `ci` | `ci: test the reader on Python 3.10 and 3.12` |
| `chore` | `chore: organize historical simulator source files` |
