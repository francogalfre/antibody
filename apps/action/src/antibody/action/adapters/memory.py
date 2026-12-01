from antibody.ai.engineer.schema import MemoryRevision
from antibody.ai.memory.file.edit import replace_section_lines
from antibody.ai.memory.file.render import render_memory_text
from antibody.ai.memory.file.schema import SectionEdit
from antibody.contracts.memory.enums import MemorySectionName
from antibody.contracts.memory.schema import MemoryFile


class RunMemoryStore:
    def __init__(self, memory: MemoryFile, comment_bodies: tuple[str, ...]) -> None:
        self.memory = memory
        self.comment_bodies = comment_bodies

    def read_section(self, section: MemorySectionName) -> tuple[str, ...]:
        """Return the lines of one memory section."""
        for candidate in self.memory.sections:
            if candidate.name == section:
                return candidate.lines

        return ()

    def revise_section(self, section: MemorySectionName, lines: tuple[str, ...]) -> MemoryRevision:
        """Return the whole memory file with one section replaced, or the reason it was refused."""
        edit = SectionEdit(section_name=section, lines=lines, comment_bodies=self.comment_bodies)

        try:
            revised = replace_section_lines(self.memory, edit)

        except ValueError as error:
            return MemoryRevision(content=None, refusal_reason=str(error))

        return MemoryRevision(content=render_memory_text(revised), refusal_reason=None)
