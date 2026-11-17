class MemoryFormatError(ValueError):
    pass


class MemorySectionOverBudgetError(ValueError):
    pass


class MemoryTotalOverBudgetError(ValueError):
    pass


class MemoryLineNotFoundError(ValueError):
    pass


class MemoryVerbatimCopyError(ValueError):
    pass
