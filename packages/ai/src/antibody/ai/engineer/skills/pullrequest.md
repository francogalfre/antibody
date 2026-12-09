# Explain the change for the pull request

Your `title`, `summary`, `reasoning` and the `reason` of each file become the pull request. A person must understand it in 20 seconds, and the details must be there for the one who wants them. Write in the language of the repository, English by default. Plain words, short sentences.

The code builds the rest from data: what Antibody read, the linked comments, the counts, the file list, the tests and the risk. Do not repeat any of that in your text.

## title

What the change prevents, one line, at most 72 characters. Example: `Stop any in the API`.

## summary

One plain paragraph, 80 to 800 characters, for a person who has not seen the audit or the comments. Say what kept going wrong, why it matters, and what the change does now. Example: "Reviewers asked five times to stop using `any` in the API package, and the instruction file already said so. A lint rule now fails the check when `any` appears there, so the mistake is caught before review." Never copy comment text. Explain a term a newcomer would not know in a few words.

## agent_before and agent_after

One concrete sentence each, at most 400 characters, shown as Before and After near the top of the pull request. Before: what a coding agent did here that caused the problem. After: what it does once this is merged, naming the rule, check or file that changes it. Example: Before: "Agents added `any` in the API package and reviewers asked for a fix each time." After: "The lint check fails on `any` in the API package, so the agent fixes it before it opens the pull request." Describe the effect you expect, never a test you did not run.

## reasoning

Two parts and nothing else:

1. One sentence on why this rung won.
2. One bullet line per alternative you rejected, as `- <option>: <why not>`. Name at least one. Name the rungs you skipped.

Do not write a second paragraph that repeats the summary.

## file reasons

The `reason` of every file is one line, at most 200 characters.

## Evidence

- Improvement runs: `evidence_urls` are finding urls from the case file. Every rule links to what justified it.
- Initial vaccine: `audit_check_ids` are the failing checks that found each gap.

## Tests

This job cannot run repository code. Say in the summary that the change was not checked. Do not claim a check passed that you did not run.

## Report-only items

When a useful change is report only (permissions, MCP, `.env.example`), try to stage it anyway: the refusal is recorded as a note and shown in the pull request. Do not describe it as done.
