from antibody.agent.preset.enums import AgentRole

TOKENS_PER_PRICE_UNIT = 1_000_000
REQUEST_LIMIT_PER_ROLE: dict[AgentRole, int] = {
    AgentRole.READER: 3,
    AgentRole.ENGINEER: 40,
    AgentRole.CRITIC: 3,
    AgentRole.JUDGE: 3,
}
