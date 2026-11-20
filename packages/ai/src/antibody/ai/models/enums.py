from enum import StrEnum


class AgentRole(StrEnum):
    READER = "reader"
    ENGINEER = "engineer"
    REVIEWER = "reviewer"
    JUDGE = "judge"
