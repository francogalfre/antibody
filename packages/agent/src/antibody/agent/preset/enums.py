from enum import StrEnum


class AgentRole(StrEnum):
    READER = "reader"
    ENGINEER = "engineer"
    CRITIC = "critic"
    JUDGE = "judge"
