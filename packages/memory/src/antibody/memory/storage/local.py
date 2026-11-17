import os
from pathlib import Path


class LocalTextFileSystem:
    def read_text(self, path: Path) -> str | None:
        """Read a UTF-8 text file.

        Args:
            path: File to read.

        Returns:
            The text, or None when the file does not exist.
        """
        if not path.is_file():
            return None

        return path.read_text(encoding="utf-8")

    def write_text(self, path: Path, text: str) -> None:
        """Write a UTF-8 text file, creating missing parent directories.

        Args:
            path: File to write.
            text: Text to store.
        """
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def replace_path(self, source: Path, destination: Path) -> None:
        """Move a file over another one in a single atomic step.

        Args:
            source: File to move.
            destination: File to replace.
        """
        source.replace(destination)

    def sync_file(self, path: Path) -> None:
        """Flush a written file to disk so a later rename never exposes empty content.

        Args:
            path: File to flush.
        """
        descriptor = os.open(path, os.O_RDONLY)

        try:
            os.fsync(descriptor)
        finally:
            os.close(descriptor)
