from antibody.contracts.trial.enums import TrialAgent

CODING_AGENT_VARIABLES: dict[TrialAgent, str] = {
    TrialAgent.CLAUDE_CODE: "CLAUDE_CODE_OAUTH_TOKEN",
    TrialAgent.CODEX: "OPENAI_API_KEY",
}

TASK_CANDIDATES_MAX_COUNT = 5
FIELD_SEPARATOR = "\x1f"
RECORD_SEPARATOR = "\x1e"
TASK_LOG_FORMAT = "--format=%H%x1f%P%x1f%s%x1f%b%x1e"
