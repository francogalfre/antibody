from pathlib import Path

from antibody.contracts.memory.enums import MemorySectionName

MEMORY_FILE_PATH = Path(".antibody/memory.md")
MEMORY_TITLE = "# Antibody memory"
SECTION_HEADING_PREFIX = "## "
BULLET_PREFIX = "- "

SECTION_TITLES: dict[MemorySectionName, str] = {
    MemorySectionName.OVERVIEW: "Overview",
    MemorySectionName.STACK: "Stack",
    MemorySectionName.COMMANDS: "Commands",
    MemorySectionName.CONVENTIONS: "Conventions",
    MemorySectionName.DECISIONS: "Decisions",
    MemorySectionName.REJECTED: "Rejected proposals",
    MemorySectionName.QUESTIONS: "Open questions",
}

SECTION_ALIASES: dict[str, MemorySectionName] = {
    **{title.casefold(): name for name, title in SECTION_TITLES.items()},
    "rejected": MemorySectionName.REJECTED,
    "questions": MemorySectionName.QUESTIONS,
}
