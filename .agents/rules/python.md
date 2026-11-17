---
description: Python rules for the agent, the Action and every Python package
paths:
  - "**/*.py"
  - "**/pyproject.toml"
---

# Python

Full rules: `documentation/code.md`. The ones broken most often:

- Python 3.13, pyright strict. No `Any`, no `cast`, no `# type: ignore`, no `# noqa`.
- Each module starts with a one to three line docstring. Public functions and classes get a short Google-style docstring (`Args`, `Returns`, `Raises`). No inline `#` comments.
- One word per file and folder. Feature subfolders. Models, protocols and enums go in the feature's `schema.py`; each behavior gets its own module.
- Functions under 20 lines, one job, one collaborator. A module wraps at most one external library.
- Absolute imports only: `from antibody.<package>.<feature>.<module> import ...`.
- Shared types come from `antibody.contracts`. Never redefine a contract.
- Collaborators are passed in and typed by a `Protocol`. Tests pass fakes, never `unittest.mock` or `monkeypatch`.
- Logs through structlog with an event name. No `print`.
