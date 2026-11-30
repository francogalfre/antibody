from antibody.harness.allowlist import locations

SETTINGS_ALLOWED_KEYS = {
    locations.CLAUDE_SETTINGS_FILE: frozenset({"hooks"}),
    locations.CURSOR_HOOKS_FILE: frozenset({"hooks", "version"}),
}

HOOK_COMMAND_KEY = "command"

PROJECT_DIRECTORY_VARIABLE = r"\"?\$\{?CLAUDE_PROJECT_DIR\}?\"?"

PROJECT_DIRECTORY_PLACEHOLDER = "project"

UNSAFE_COMMAND_PATTERNS = (
    r"\b(?:curl|wget|nc|ncat|netcat|socat|telnet|ssh|scp|ftp|tftp)\b",
    r"\b(?:ba|z|da|k)?sh\s+-\w*c\b",
    r"\b(?:eval|source)\b",
    r"\b(?:python3?|node|perl|ruby)\s+-\w*[ce]\b",
    r"\|\s*(?:ba|z|da|k)?sh\b",
    r"(?:^|[\s\"'=;&|(<>])/",
    r"(?:^|[\s\"'=;&|(<>])~",
    r"\$\{?HOME\b",
    r"(?:^|[\s\"'/])\.\.(?:/|$|\s|\"|')",
)
