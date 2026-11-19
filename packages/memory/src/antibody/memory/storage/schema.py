from pathlib import Path
from typing import Protocol


class TextFileSystem(Protocol):
    def read_text(self, path: Path) -> str | None:
        """Read a text file.

        Args:
            path: File to read.

        Returns:
            The text, or None when the file does not exist.
        """
        ...

    def write_text(self, path: Path, text: str) -> None:
        """Write a text file.

        Args:
            path: File to write.
            text: Text to store.
        """
        ...

    def replace_path(self, source: Path, destination: Path) -> None:
        """Move a file over another one in a single atomic step.

        Args:
            source: File to move.
            destination: File to replace.
        """
        ...

    def sync_file(self, path: Path) -> None:
        """Flush a written file to durable storage.

        Args:
            path: File to flush.
        """
        ...
