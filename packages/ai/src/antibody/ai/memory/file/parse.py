from antibody.ai.memory.file.defaults import (
    BULLET_PREFIX,
    SECTION_ALIASES,
    SECTION_HEADING_PREFIX,
)
from antibody.ai.memory.file.errors import MemoryFormatError
from antibody.contracts.memory.enums import MemorySectionName
from antibody.contracts.memory.schema import MemoryFile, MemorySection


def _strip_bullet(line: str) -> str:
    stripped = line.strip()
    return stripped.removeprefix(BULLET_PREFIX.strip()).strip()


def _read_section_name(heading_line: str) -> MemorySectionName:
    title = heading_line.removeprefix(SECTION_HEADING_PREFIX).strip().casefold()

    if title not in SECTION_ALIASES:
        message = f"Unknown memory section: {title}"
        raise MemoryFormatError(message)

    return SECTION_ALIASES[title]


def _collect_lines_by_section(text: str) -> dict[MemorySectionName, list[str]]:
    lines_by_section: dict[MemorySectionName, list[str]] = {}
    current: list[str] | None = None

    for line in text.splitlines():
        if line.startswith(SECTION_HEADING_PREFIX):
            section_name = _read_section_name(line)

            if section_name in lines_by_section:
                message = f"Duplicate memory section: {section_name.value}"
                raise MemoryFormatError(message)

            current = lines_by_section.setdefault(section_name, [])
        elif current is not None and line.strip():
            current.append(_strip_bullet(line))

    return lines_by_section


def parse_memory_text(text: str) -> MemoryFile:
    """Parse the text of memory.md into a memory file with all seven sections.

    Text before the first section heading is ignored. Missing sections become empty.

    Args:
        text: Markdown text of memory.md.

    Returns:
        The memory file, sections in the fixed order.

    Raises:
        MemoryFormatError: When a heading is unknown or appears twice.
    """
    lines_by_section = _collect_lines_by_section(text)
    return MemoryFile(
        sections=tuple(
            MemorySection(name=name, lines=tuple(lines_by_section.get(name, ())))
            for name in MemorySectionName
        )
    )
