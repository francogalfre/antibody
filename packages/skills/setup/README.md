# setup

The `setup-antibody` skill for coding agents (Claude Code, Codex, Cursor). It guides an agent to install Antibody in a repository through a setup pull request.

## Responsibilities

- Check the repository is on GitHub and has no Antibody workflow yet.
- Ask for agents, frequency, model provider, preset, budget and trial, with the contract defaults.
- Create the branch `antibody/setup`, fill the templates in `references/` and write `.github/workflows/antibody.yml` and `.antibody/config.yml`.
- Tell the user to run `gh secret set ANTIBODY_MODEL_KEY`, and explain the optional trial secret and variable.
- Validate, commit and open the pull request.

## Never

- Write the LLM key into any file.
- Merge the setup pull request or edit files outside the workflow and `.antibody/config.yml`.

## Layout

```text
setup/
  README.md
  SKILL.md
  references/
    workflow.yml    copy of apps/action/template/workflow.yml
    config.yml      copy of apps/action/template/config.yml
```

## Keeping it in sync

`references/` is a copy so the skill is self-contained. When `apps/action/template/` changes, copy the files again and update the placeholder list in `SKILL.md`.

## Done when

An agent can open a valid setup pull request from `SKILL.md`. It follows `feature/action` in phase 4 of [plan.md](../../../documentation/plan.md).
