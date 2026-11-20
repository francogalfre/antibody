import re

BOT_COMMAND_VERBS = "review|summarize|fix|help|run|retry|approve|resolve"
MENTION_COMMAND = rf"@[\w-]+(?:\[bot\])?\s+(?:please\s+)?(?:{BOT_COMMAND_VERBS})\b"
SLASH_COMMAND = r"/[\w-]+"
BOT_COMMAND_PATTERN = re.compile(
    rf"^\s*(?:{MENTION_COMMAND}|{SLASH_COMMAND})[^\n]*$", re.IGNORECASE
)
