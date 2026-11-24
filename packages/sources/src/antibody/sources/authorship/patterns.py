import re

CODING_AGENT_NAMES = r"(?:claude|codex|cursor|copilot|gemini|aider|devin)"
AGENT_TRAILER_PATTERN = re.compile(
    rf"co-authored-by:\s*{CODING_AGENT_NAMES}"
    rf"|generated (?:with|by)\s+\[?{CODING_AGENT_NAMES}"
    r"|^aider:\s",
    re.IGNORECASE | re.MULTILINE,
)
