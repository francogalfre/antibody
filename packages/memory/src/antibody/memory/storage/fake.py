from pathlib import Path


class InMemoryTextFileSystem:
    def __init__(self, texts_by_path: dict[Path, str] | None = None) -> None:
        self.texts_by_path: dict[Path, str] = dict(texts_by_path or {})
        self.written_paths: list[Path] = []
        self.synced_paths: list[Path] = []

    def read_text(self, path: Path) -> str | None:
        """Read a text file from memory.

        Args:
            path: File to read.

        Returns:
            The text, or None when the file does not exist.
        """
        return self.texts_by_path.get(path)

    def write_text(self, path: Path, text: str) -> None:
        """Store a text file in memory and remember the write.

        Args:
            path: File to write.
            text: Text to store.
        """
        self.written_paths.append(path)
        self.texts_by_path[path] = text

    def replace_path(self, source: Path, destination: Path) -> None:
        """Move a stored file over another one.

        Args:
            source: File to move.
            destination: File to replace.
        """
        self.texts_by_path[destination] = self.texts_by_path.pop(source)

    def sync_file(self, path: Path) -> None:
        """Remember that a file was flushed, failing when it does not exist.

        Args:
            path: File to flush.
        """
        if path not in self.texts_by_path:
            raise FileNotFoundError(path)

        self.synced_paths.append(path)
