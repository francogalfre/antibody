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
    "To undo this, revert the merge commit. "
    "Closing the pull request without merging records the topic as rejected, "
    "so Antibody will not propose it again."
)
COMMANDS_TEXT = (
    "Reply `/antibody why` to ask for the reasoning, `/antibody ignore` to dismiss this topic, "
    "or `/antibody smaller` to ask for a smaller change."
)
SENSITIVE_RISK_TEXT = (
    "This pull request changes git hooks, CI checks or setup scripts. "
    "Read every file below line by line before you merge it."
)
STANDARD_RISK_TEXT = "Standard risk: instructions, lint and format configuration, memory."
