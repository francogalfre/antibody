from antibody.contracts.finding.enums import FindingSource

TITLE_PREFIX = "Antibody: "
TITLE_MAX_LENGTH = 60
GITHUB_URL_PREFIX = "https://github.com/"
LINK_REMOVED_TEXT = "[link removed]"
MENTION_BREAK = "@\u200b"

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
    "This pull request changes git hooks, CI checks or setup scripts. "
    "Read every file below line by line before you merge it."
)
STANDARD_RISK_TEXT = "Standard risk: instructions, lint and format configuration, memory."
NOT_RUN_TEXT = (
    "Not run in the agent job: the agent job never executes repository code, so the rule "
    "has not been executed yet. The trial and the checks of your CI decide."
)
NO_LEFTOVER_TEXT = "Nothing was left out: every problem named above is covered by this change."
