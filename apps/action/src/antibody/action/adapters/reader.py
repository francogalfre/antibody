from pathlib import Path

from antibody.action.adapters.limits import HISTORY_ENTRIES_MAX_COUNT
from antibody.action.adapters.search import search_checkout
from antibody.ai.engineer.schema import CoChange, SearchHit
from antibody.harness.allowlist.escape import find_escape_reason
from antibody.harness.allowlist.secret import is_path_secret
from antibody.harness.inventory.read import read_regular_text_file
from antibody.harness.inventory.walk import list_relative_file_paths
from antibody.trial.command.schema import CommandRunner
from antibody.trial.history.read import read_history
from antibody.trial.history.schema import CoChangePair, HistoryRequest


def convert_pair(pair: CoChangePair, focus_path: str | None) -> CoChange:
    """Name a co-change pair after the file that changed with the focus path."""
    if focus_path is None:
        return CoChange(
            path=f"{pair.first_path} + {pair.second_path}", changed_together_count=pair.commit_count
        )

    other_path = pair.second_path if pair.first_path == focus_path else pair.first_path

    return CoChange(path=other_path, changed_together_count=pair.commit_count)


class CheckoutRepositoryReader:
    def __init__(self, checkout_directory: Path, runner: CommandRunner) -> None:
        self.checkout_directory = checkout_directory
        self.runner = runner

    def read_file(self, path: str) -> str | None:
        """Read a regular file inside the checkout, never following symlinks."""
        if find_escape_reason(path) is not None or is_path_secret(path):
            return None

        return read_regular_text_file(self.checkout_directory, path)

    def list_files(self, directory: str) -> tuple[str, ...]:
        """List the files under a directory of the checkout, never outside it."""
        if find_escape_reason(directory) is not None:
            return ()

        prefix = f"{directory.rstrip('/')}/"
        paths = list_relative_file_paths(self.checkout_directory)

        return tuple(path for path in paths if path.startswith(prefix) and not is_path_secret(path))

    def search_code(self, query: str) -> tuple[SearchHit, ...]:
        """Search the checkout for text, with bounded work."""
        return search_checkout(self.checkout_directory, query)

    def read_history(self, path: str | None) -> tuple[CoChange, ...]:
        """List files that change together in the commit log, around a path when given."""
        focus_paths = () if path is None else (path,)
        request = HistoryRequest(
            repository_directory=self.checkout_directory, focus_paths=focus_paths
        )
        pairs = read_history(self.runner, request)

        return tuple(convert_pair(pair, path) for pair in pairs[:HISTORY_ENTRIES_MAX_COUNT])
