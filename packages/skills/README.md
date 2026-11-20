# skills

Skills Antibody ships for coding agents. They are Markdown only, with no code to build.

## Responsibilities

- `setup/`: the `setup-antibody` skill, which installs Antibody through a setup pull request.

## Never

- Contain executable code or a secret.
- Duplicate documentation. A skill points to `documentation/` for what Antibody does.

## Layout

```text
skills/
  README.md
  setup/
    README.md
    SKILL.md
    references/
      workflow.yml    copy of apps/action/template/workflow.yml
      config.yml      copy of apps/action/template/config.yml
```

## Done when

An agent can open a valid setup pull request from `setup/SKILL.md` alone.
