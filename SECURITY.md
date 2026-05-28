# Security Policy

## Supported versions

| Version | Supported          |
| ------- | ------------------ |
| 0.2.x   | ✅                 |
| 0.1.x   | ✅                 |
| < 0.1   | ❌                 |

## Reporting a vulnerability

Please **do not** open a public GitHub issue for security problems.

Email `security@robocopilot.dev` with:

- A description of the issue and its impact
- Steps to reproduce / proof of concept
- Affected versions and environment

We aim to acknowledge within **48 hours** and provide a fix or mitigation
within **14 days** for high-severity issues.

## Disclosure policy

We follow a **coordinated disclosure** model:

1. We confirm and reproduce the report.
2. We develop and review a patch.
3. We release the patch and credit the reporter (unless they prefer otherwise).
4. We publish a CVE / GitHub Security Advisory.

## Scope

The LLM agent has the ability to read/write files within the configured
workspace mount. Hardening tips and sandbox profiles are documented in
[`docs/architecture.md`](docs/architecture.md#security-model).