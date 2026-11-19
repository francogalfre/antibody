from antibody.contracts.memory.enums import MemorySectionName

MAXIMUM_LINES_PER_SECTION: dict[MemorySectionName, int] = {
    MemorySectionName.OVERVIEW: 8,
    MemorySectionName.STACK: 12,
    MemorySectionName.COMMANDS: 15,
    MemorySectionName.CONVENTIONS: 25,
    MemorySectionName.DECISIONS: 20,
    MemorySectionName.REJECTED: 20,
    MemorySectionName.QUESTIONS: 10,
}
MAXIMUM_TOTAL_LINES = 100
MINIMUM_VERBATIM_WORD_COUNT = 6
MINIMUM_VERBATIM_CHARACTER_COUNT = 40
MAXIMUM_LINE_LENGTH_IN_CHARACTERS = 200
