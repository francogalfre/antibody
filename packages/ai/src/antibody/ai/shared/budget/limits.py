from antibody.ai.shared.models.enums import AgentRole

REQUEST_LIMIT_PER_ROLE: dict[AgentRole, int] = {
    AgentRole.READER: 3,
    AgentRole.ENGINEER: 20,
    AgentRole.REVIEWER: 3,
    AgentRole.JUDGE: 3,
}
TOKENS_PER_PRICE_UNIT = 1_000_000
CHARACTERS_PER_TOKEN = 4
ESTIMATED_REVIEW_OUTPUT_TOKENS = 1_500
OUTPUT_TOKENS_LIMIT_PER_ROLE: dict[AgentRole, int] = {
    AgentRole.READER: 4_000,
    AgentRole.ENGINEER: 8_000,
    AgentRole.REVIEWER: 8_000,
    AgentRole.JUDGE: 1_000,
}
TOOL_CALL_LIMIT_PER_ROLE: dict[AgentRole, int] = {
    AgentRole.READER: 0,
    AgentRole.ENGINEER: 40,
    AgentRole.REVIEWER: 0,
    AgentRole.JUDGE: 0,
}
REVISION_REQUEST_LIMIT = 10
REVISION_TOOL_CALLS_LIMIT = 10
