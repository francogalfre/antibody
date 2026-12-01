from antibody.ai.memory.file.defaults import (
    BULLET_PREFIX,
    MEMORY_TITLE,
    SECTION_HEADING_PREFIX,
    SECTION_TITLES,
)
from antibody.contracts.memory.schema import MemoryFile, MemorySection


def _render_section(section: MemorySection) -> list[str]:
    heading = SECTION_HEADING_PREFIX + SECTION_TITLES[section.name]
    return [heading, *(BULLET_PREFIX + line for line in section.lines), ""]


def render_memory_text(memory: MemoryFile) -> str:
    """Render a memory file as markdown, always the same text for the same memory.

    Args:
        memory: Memory file to render.

    Returns:
        Markdown text ending with a single newline.
    """
    lines = [MEMORY_TITLE, ""]

    for section in memory.sections:
        lines.extend(_render_section(section))

    return "\n".join(lines).rstrip("\n") + "\n"
