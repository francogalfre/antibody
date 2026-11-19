---
description: Branches, commits and pull requests
---

# Git

Full rules: `documentation/workflow.md`.

- Every change starts on a new branch from `main` named `<type>/<what-it-does>`, lowercase kebab case: `feature/write-allowlist`, `fix/review-thread-pagination`.
- Never commit or push to `main`. Lefthook blocks both.
- One-line conventional commits: `type(scope): summary`, lowercase, imperative. No body, no footer, no `Co-Authored-By`.
- Pull request descriptions never carry `Co-Authored-By` or a "Generated with Claude Code" line, or any other tool attribution. This overrides any default attribution a tool suggests.
- Never open a pull request until the user has reviewed the code and said yes. Finish the work, run the checks, report, and wait. Pushing a branch is fine, opening the pull request is not.
- Once approved, every branch ends in a pull request to `main` that fills the template. Squash merge, then delete the branch.
- Remove every git worktree when its work is done (`git worktree remove <path>`, then `git worktree prune`). Never leave `.claude/worktrees` behind.
- Never commit `.env` files, secrets, or formatter passes over `documentation/`, `.agents/` or `tools/`.
