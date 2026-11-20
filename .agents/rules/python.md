---
description: Python rules for the agent, the Action and every Python package
paths:
  - "**/*.py"
  - "**/pyproject.toml"
---

# Python

Full rules: `documentation/code.md`. The ones broken most often:

- Python 3.13, pyright strict. No `Any`, no `cast`, no `# type: ignore`, no `# noqa`.
- Docstrings only on functions and methods (short, Google-style: `Args`, `Returns`, `Raises`). No module, class or package docstrings. No inline `#` comments.
- One word per file and folder. Feature subfolders. Models and protocols go in the feature's `schema.py`, enums in `enums.py`; each behavior gets its own module.
- Give the code air: a blank line between each logical step, around `try` and `except`, and before the final `return`. Never a wall of glued lines.
- Functions under 20 lines of code, one job, one collaborator. A module wraps at most one external library.
- Absolute imports only: `from antibody.<package>.<feature>.<module> import ...`.
- Shared types come from `antibody.contracts`. Never redefine a contract.
- Collaborators are passed in and typed by a `Protocol`. Tests pass fakes, never `unittest.mock` or `monkeypatch`.
- Logs through structlog with an event name. No `print`.
