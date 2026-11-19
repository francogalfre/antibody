# trial

The optional sandbox trial. It measures whether a proposed harness patch helps, using the team's own coding agent inside the runner.

## Responsibilities

- Create git worktrees: one per run, at the base commit, with the patch applied on the patched side.
- Run the team's coding agent (Claude Code or Codex) headless on an old task, with tools limited to reading and editing, using the user's own subscription or key passed as an explicit environment mapping.
- Run the repository's own check command in a worktree and return a `CheckResult` with a capped output excerpt.
- Read git history for files that change together (`read_history`), for the engineer.
- Report honest counts: three runs per side, never a claim from one run.
- The only package that imports `subprocess`.

## Never

- Write to GitHub or hold a write token.
- Feed review comment text to the coding agent. The task is the old pull request title and description only.
- Be imported by `antibody.agent`. The agent asks the pipeline, which calls this package.
- Report an improvement the counts do not show.
- Use a shell. Every command is an explicit argument list, its executable checked against an allowlist (`git`, `claude`, `codex`, plus the executables of the repository check commands). Shells, `env`, `sudo` and paths are always refused.

## Layout

```text
src/antibody/trial/
  command/    CommandRunner protocol, real subprocess runner, scripted fake, allowlist, minimal environment
  worktree/   add and remove worktrees, apply a Patch after re-validating every path
  agent/      build and run the headless Claude Code or Codex command
  check/      run the repository check command
  history/    co-change pairs from git log
  compare/    run three per side, take judge verdicts, build the TrialResult and the sentence
tests/        mirrors the source, plus one real git integration test in tests/integration/git.py
```

## How the pieces are wired

- The action builds `SubprocessCommandRunner(workspace, build_allowed_executables(check_commands), os.environ)`. The runner forwards only `PATH`, `HOME`, `LANG`, `LC_ALL` and `TMPDIR` from its own environment. GitHub tokens and LLM keys reach a child only through the request's explicit `environment`.
- `run_trial(runner, judge, request)` needs a `TrialJudge` (async `judge_run`), which lives in `antibody.agent` and is wired by the action. Each run gets a fresh worktree, removed afterwards.
- `describe_trial_result` produces: "3 of 3 without the change repeated the problem, 0 of 3 with it. This is evidence, not proof."

## Headless flags and sources

- Claude Code: `claude -p <task> --allowedTools Read,Edit,Write,Glob,Grep --permission-mode acceptEdits --output-format json`. Source: Claude Code headless documentation and CLI reference (code.claude.com/docs), cross-checked with web search on 2026-11-18. The task text always starts with `Task: ` so it can never be read as a flag.
- Codex: `codex exec --sandbox workspace-write --cd <worktree> --ephemeral <task>`. Source: developers.openai.com/codex/noninteractive. `codex exec` is read-only by default and never prompts; `--full-auto` was removed in favor of `--sandbox workspace-write`.
- Both were verified from search results, not by running the CLIs. Tests never execute them.

## Depends on

- `antibody.contracts` (`Patch`, `CheckResult`, `TrialResult`, `JudgeVerdict`, `TrialAgent`).
- The standard library. `subprocess` appears only in `command/real.py`.

## Done when

Worktrees, the headless coding agent command and check running work against a fixture repository, and counts are reported honestly. See [plan.md](../../documentation/plan.md).
