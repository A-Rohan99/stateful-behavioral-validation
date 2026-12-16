## What and why

<!-- What changed, and the problem it solves. Link the ClickUp task. -->

## How it was verified

<!-- Paste the commands you ran and their real output. Say what you could not test. -->

## Checklist

- [ ] Branch is up to date with `main`
- [ ] `uv run ruff format --check . && uv run ruff check . && uv run mypy && uv run pytest` passes
- [ ] `shellcheck` passes on every changed `.sh` file
- [ ] New behaviour has tests, and they fail without the change
- [ ] No model files, engine builds, run traces, secrets or personal paths are committed
- [ ] Every number, commit hash and link was measured or opened, never guessed
- [ ] `SESSION-LOG.md` has an entry naming the agent used; `TODO.md` is current
- [ ] I read the full diff myself and can explain every line
