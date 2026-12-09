from enum import StrEnum


class ScriptRefusal(StrEnum):
    NOT_SHELL = "A check script is written in shell, so every command in it can be verified."
    UNSAFE_COMMAND = (
        "A check script must call commands inside the repository and never fetch from the "
        "network or run a shell string."
    )
    UNKNOWN_COMMAND = (
        "A check script may only run commands the repository manifests already declare: "
        "package scripts, Makefile targets, justfile recipes and the detected linters, "
        "type checkers and test runners."
    )
    NO_COMMAND = "A check script needs at least one command that checks the repository."
