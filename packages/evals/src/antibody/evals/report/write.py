from pathlib import Path

from antibody.contracts.base.model import ContractModel


def write_report_json(report: ContractModel, path: Path) -> None:
    """Write a report as indented JSON.

    Args:
        report: A grouping or agent report.
        path: Where to write the file.
    """
    path.write_text(report.model_dump_json(indent=2) + "\n", encoding="utf-8")
