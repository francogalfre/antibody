from pathlib import Path


def list_fixture_directories(fixtures_directory: Path) -> tuple[Path, ...]:
    """List the fixture folders in name order.

    Args:
        fixtures_directory: Folder that holds one folder per fixture.

    Returns:
        The fixture folders, sorted by name.
    """
    return tuple(sorted(path for path in fixtures_directory.iterdir() if path.is_dir()))
