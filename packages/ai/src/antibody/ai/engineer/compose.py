from pydantic import ValidationError

from antibody.ai.engineer.messages import INVALID_FILE_ARGUMENTS_MESSAGE
from antibody.ai.engineer.unquote import remove_stray_quoting
from antibody.contracts.patch.enums import PatchAction
from antibody.contracts.patch.schema import PatchFile


def compose_patch_file(
    path: str, action: PatchAction, content: str | None, reason: str
) -> PatchFile | str:
    """Build a file change from the arguments of the write tool.

    Args:
        path: Repository-relative path.
        action: Create, replace or delete.
        content: The full new text, absent for delete. Quoting some models add is removed.
        reason: Why the file changes.

    Returns:
        The file change, or one sentence saying exactly what is wrong with the arguments.
    """
    try:
        return PatchFile(
            path=path, action=action, content=remove_stray_quoting(content), reason=reason
        )

    except ValidationError as error:
        details = "; ".join(
            f"{'.'.join(str(part) for part in detail['loc']) or 'file change'}: {detail['msg']}"
            for detail in error.errors()
        )

        return INVALID_FILE_ARGUMENTS_MESSAGE.format(details=details)
