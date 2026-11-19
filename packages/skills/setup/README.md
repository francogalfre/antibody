# setup

The `setup-antibody` skill for coding agents. It guides an agent to install Antibody in a repository through a setup pull request.

## Responsibilities

- Add the workflow and `.antibody/config.yml` on a branch and open the setup pull request.
- Ask the user for frequency and model preset, and tell them which secret to add.
- Point to [the engineering documentation](../../../documentation/engineering.md) for what Antibody does.

## Never

- Write the LLM key into any file.
- Merge the setup pull request or edit files outside the workflow and `.antibody/config.yml`.
- Duplicate the workflow template. It reads the one shipped by `apps/action`.

## Layout

```text
skills/setup/
  README.md
  SKILL.md                written when apps/action ships the workflow template
```

## Depends on

- `apps/action/workflow/template.yml` for the workflow content.

## Done when

`SKILL.md` exists and an agent can open a valid setup pull request from it. It follows `feature/action` in phase 4 of [plan.md](../../../documentation/plan.md).
