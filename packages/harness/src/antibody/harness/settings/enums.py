from enum import StrEnum


class SettingsRefusal(StrEnum):
    DELETED = "Agent settings files are never deleted, only their hooks may change."
    INVALID_JSON = "The agent settings file is not a valid JSON object."
    CURRENT_INVALID = "The current agent settings file is not a valid JSON object."
    FORBIDDEN_KEY = "Only the hooks of an agent settings file may change, never its other keys."
    UNSAFE_HOOK = (
        "A hook command must call a script inside the repository and never fetch from "
        "the network or run a shell string."
    )
