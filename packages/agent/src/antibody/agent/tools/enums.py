from enum import StrEnum


class CheckKind(StrEnum):
    LINT = "lint"
    TYPES = "types"
    TESTS = "tests"
