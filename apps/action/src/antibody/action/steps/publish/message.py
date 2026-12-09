from antibody.action.steps.publish.limits import COMMIT_MESSAGE_MAX_LENGTH, COMMIT_MESSAGE_PREFIX
from antibody.action.writer.truncate import truncate_at_word_boundary
from antibody.contracts.patch.schema import Patch


def build_commit_message(patch: Patch) -> str:
    """Build the one-line commit message from the first line of the patch title only."""
    first_line = (patch.title.splitlines() or [""])[0].strip()

    return truncate_at_word_boundary(
        f"{COMMIT_MESSAGE_PREFIX}{first_line}", COMMIT_MESSAGE_MAX_LENGTH
    )
