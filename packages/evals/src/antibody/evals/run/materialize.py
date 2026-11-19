from pathlib import Path

from antibody.contracts.harness.schema import HarnessFile


def write_harness_files(harness_files: tuple[HarnessFile, ...], directory: Path) -> None:
    """Write the harness files of a fixture into a folder that stands for the checkout.

    Args:
        harness_files: The files recorded in the fixture.
        directory: An existing empty folder.
    """
    for harness_file in harness_files:
        target = directory / harness_file.path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(harness_file.content, encoding="utf-8")
