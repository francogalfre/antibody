from antibody.contracts.finding.enums import FindingSource

TITLE_PREFIX = "Antibody: "
TITLE_MAX_LENGTH = 60
GITHUB_URL_PREFIX = "https://github.com/"
LINK_REMOVED_TEXT = "[link removed]"
MENTION_BREAK = "@\u200b"
ISSUE_REFERENCE_BREAK = "\u200b"
COMMENTS_LISTED_MAX_COUNT = 30
DESCRIPTION_COMMENTS_MAX_COUNT = 5
EVIDENCE_LISTED_MAX_COUNT = 15
NOTES_MAX_CHARACTERS = 300
NOT_SUMMARIZED_TEXT = "not summarized"
NO_EVIDENCE_TEXT = "No linked evidence."
READ_INTRO_TEXT = (
    "Antibody read the review comments and CI failures of the last {days} "
    "({start} to {end}): {comments} from {pull_requests}{range}."
)
NOTHING_READ_TEXT = (
    "Antibody found no review comments or CI failures in the last {days} ({start} to {end})."
)
NOTHING_RECURRED_TEXT = (
    "No problem repeated in at least {minimum}, so this pull request comes from the harness "
    "audit, not from review comments."
)
NOTHING_UNADDRESSED_TEXT = "Every comment read is covered by this change."
UNADDRESSED_NO_PATH_TEXT = "No file path, so it cannot be scoped to a folder until it repeats."
UNADDRESSED_OUTSIDE_HARNESS_TEXT = (
    "On product code, which Antibody never edits. It becomes a scoped rule once it repeats."
)
UNADDRESSED_NOT_RECURRING_TEXT = "Appeared once, so it did not repeat enough to act on."
NEXT_STEPS_TEXT = "\n".join(
    [
        "1. Review the files listed in What changes.",
        "2. Run the checks locally. CI can start services, such as databases, a local run lacks.",
        "3. Merge to apply the change, or close without merging to reject it.",
    ]
)
RECURRED_TEXT = "{groups} repeated in at least {minimum}. This pull request addresses one of them."

SOURCE_NAMES: dict[FindingSource, str] = {
    FindingSource.CODERABBIT: "CodeRabbit",
    FindingSource.GREPTILE: "Greptile",
    FindingSource.COPILOT: "Copilot",
    FindingSource.BOT: "other bots",
    FindingSource.HUMAN: "human reviewers",
    FindingSource.CI: "CI",
}

REVERT_TEXT = (
    "To reject this change, close the pull request without merging. "
    "Antibody records the topic as rejected and will not propose it again. "
    "To undo it after merging, revert the merge commit."
)
SENSITIVE_RISK_TEXT = (
    "This pull request changes git hooks, check scripts, CI checks or setup scripts. "
    "Read every file below line by line before you merge it."
)
STANDARD_RISK_TEXT = (
    "Standard risk: instructions, lint and format configuration, memory. "
    "No product code, dependency or workflow is touched."
)
AGENT_BEHAVIOR_HEADING = "## 🤖 How agents behave after this"
STATIC_CHECKS_TEXT = (
    "Checked by Antibody before this pull request was opened: every path is on the write "
    "allowlist, and the content passes the static checks (file syntax, skill frontmatter, "
    "check script commands, hook safety). No repository code ran in these checks."
)
CI_VERIFIES_TEXT = "Your CI checks on this pull request are the verification that counts."
NOT_RUN_TEXT = (
    "Not run in the agent job: the agent job never executes repository code, so the rule "
    "has not been executed yet. The trial and the checks of your CI decide."
)
NO_LEFTOVER_TEXT = "No harness problem was left out of this change."
