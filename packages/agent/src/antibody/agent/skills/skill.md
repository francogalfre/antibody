# Mine a repository skill from git history

Use this for rung 5: the repository repeats a task and agents get it wrong, and no lint rule can capture the steps. Antibody writes its own skills from the repository's own history. It never installs third-party skills.

## Find the repeated task

1. Call `read_history` for the whole repository, then around a path from the evidence.
2. Look for sets of files that change together again and again: a new API route plus its test plus its docs entry, a new migration plus its schema file, a new package plus its workspace entry.
3. Open two or three of those changes with `read_file` and `search_code` to see the steps in order.
4. Confirm the evidence: reviewers asked for a forgotten step in more than one pull request.

## Write the skill

Place it where the repository already keeps skills (`.claude/skills/<name>/SKILL.md` or `.agents/skills/<name>/SKILL.md`). Follow the format of any skill that already exists there.

- Name: one lowercase word or a short hyphenated phrase, naming the task.
- Description: when to use it, in one sentence, so an agent can route to it.
- Body: the ordered steps, the exact files to touch, the commands to run to verify, and the mistakes reviewers keep catching.
- Short. Concrete paths and commands, taken from the history, not general advice.
- In your own words. Never paste comment text.

## Do not

- Write a skill for a one-off change.
- Duplicate a rule that already exists. Link to it.
- Add a skill when a lint rule or a verification script can enforce the same thing: climb the ladder first.
