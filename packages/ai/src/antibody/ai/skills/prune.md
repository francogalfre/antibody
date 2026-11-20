# Prune the harness

Use this on every run, and for rung 8. Every file in the harness costs every future agent session. Remove what does not earn its place.

## What to look for

- Redundant: two files say the same thing. Keep the one closest to the code, delete the other.
- Contradictory: two rules disagree. Decide which one the repository actually follows (check the code and the lint configuration) and delete or fix the other.
- Stale: it names a command, path, folder or tool that no longer exists. Confirm with `read_file` and `search_code` first.
- Inert: the topic has a rule and the same problem keeps coming back. The text does nothing. Replace it with a stronger rung (a lint rule, a type option) in the same patch, then delete the text.
- Covered: a lint rule or a type option now enforces what a paragraph of instructions asks. Delete the paragraph.
- Silent for four weeks: the state and memory show a rule that has not fired. Propose deleting it.

## How

1. Check the memory's rejected proposals before you propose any deletion.
2. Use action `delete` with no content, or `replace` with the shortened file.
3. Cite what you checked in the reason: the file that now covers it, or the command that no longer exists.
4. Record the decision in the memory under decisions, in your own words.

## Never

- Delete a rule just because it is old.
- Delete anything outside the write set. If a stale file is a report-only or never path, mention it as a note.
