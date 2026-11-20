# Explain the change for the pull request

Your `title`, `summary` and `reasoning` become the pull request. A person must understand it in 20 seconds, and the details must be there for the one who wants them. Write in the language of the repository, English by default. Plain words, short sentences.

## title

What the change prevents, one line, at most 72 characters. Example: `Stop any in the API`.

## summary

1. One sentence that says what happened and what changes. Example: "This comment appeared in 5 pull requests in 3 weeks. The linter now catches it before review."
2. What we saw: the problem in your own words. The code attaches the linked comments from the evidence urls. Do not copy comment text.
3. What changes: one line per file with the reason.
4. Risk: say it when a file is sensitive, and why it is safe.

## reasoning

The alternatives you considered and why this rung won. Name the rungs you skipped: "A type option would not catch this because the code is valid. A scoped instruction already exists and the comments kept coming."

## Evidence

- Improvement runs: `evidence_urls` are finding urls from the case file. Every rule links to what justified it.
- Initial vaccine: `audit_check_ids` are the failing checks that found each gap.

## Tests

Call `run_check` before you submit anything that is code or configuration. This job refuses to run repository code, so the reply is a refusal: say in the summary that the change was not checked. Do not claim a check passed that you did not run.

## Report-only items

When a useful change is report only (permissions, MCP, `.env.example`), try to stage it anyway: the refusal is recorded as a note and shown in the pull request. Do not describe it as done.
