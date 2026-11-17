from enum import StrEnum


class PatchAction(StrEnum):
    CREATE = "create"
    REPLACE = "replace"
    DELETE = "delete"


class FixKind(StrEnum):
    EDIT_RULE = "edit_rule"
    ADD_SCOPED_RULE = "add_scoped_rule"
    INSTALL_SKILL = "install_skill"
    WRITE_SKILL = "write_skill"
    TUNE_REVIEWER = "tune_reviewer"
    DELETE_RULE = "delete_rule"
