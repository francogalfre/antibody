from enum import StrEnum


class StepName(StrEnum):
    COLLECT = "collect"
    AGENT = "agent"
    TRIAL = "trial"
    JUDGE = "judge"
    PUBLISH = "publish"
