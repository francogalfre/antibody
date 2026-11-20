class WorktreeCommandError(RuntimeError):
    pass


class WorktreeOutsideWorkspaceError(ValueError):
    pass


class UnsafePatchPathError(ValueError):
    pass


class PatchContentMissingError(ValueError):
    pass
