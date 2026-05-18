# Contributing to RoboCopilot-X

First — thanks for taking the time to contribute! 🤖✨

This document explains how to get a dev environment running, the contribution
workflow we expect, and the engineering standards we hold the project to.

## Code of Conduct

This project follows the [Contributor Covenant](CODE_OF_CONDUCT.md). By
participating, you are expected to uphold this code. Please report unacceptable
behavior to `conduct@robocopilot.dev`.

## Ways to contribute

- 🐛 **Bug reports** — open an issue with reproduction steps
- 💡 **Feature ideas** — open a *Discussion* before a PR
- 📝 **Docs improvements** — typo fixes welcome via direct PRs
- 🧩 **New generators / templates** — see `ros_templates/` and `isaac_templates/`
- 🧠 **Agent tools** — see `agents/tools/`
- 🌍 **Translations** — coming in v0.3

## Dev setup

```bash
git clone https://github.com/robocopilot/robocopilot-x.git
cd robocopilot-x
make setup       # installs backend deps + frontend deps + pre-commit
make dev         # runs backend + frontend in parallel
```

Backend tests:

```bash
make test-backend
```

Frontend tests / type-check:

```bash
make test-frontend
```

## Branching model

- `main` — protected, always shippable
- `feat/<topic>` — new features
- `fix/<topic>` — bug fixes
- `docs/<topic>` — docs only

## PR checklist

- [ ] Linked to an open issue (or has a clear motivation)
- [ ] `make lint` passes
- [ ] `make test` passes
- [ ] Added/updated unit tests
- [ ] Updated `CHANGELOG.md` under `[Unreleased]`
- [ ] Updated docs if user-facing
- [ ] PR description follows the template

## Coding standards

### Python (backend, agents)

- Python ≥ 3.10
- `ruff` + `black` + `mypy --strict` on touched modules
- Type hints **required** on public functions
- Docstrings (Google style) on modules and public APIs
- No top-level side effects in importable modules

### TypeScript (frontend)

- ESLint + Prettier (configured)
- Prefer server components where possible
- Tailwind utility classes; shared primitives live in `frontend/components/ui`

### Commit messages

Use [Conventional Commits](https://www.conventionalcommits.org/):

```
feat(agents): add cartesian-path moveit tool
fix(backend): correct SSE flush on disconnect
docs(ros2): document QoS overrides
```

## Releasing

Releases are cut by maintainers from `main` using `scripts/release.sh`.

## Questions?

Drop into [Discord](https://discord.gg/robocopilot) or open a Discussion.
We try to respond within 48 hours on weekdays.