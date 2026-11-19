from pathlib import Path

from antibody.action.adapters.catalog import CheckoutHarnessCatalog
from antibody.contracts.harness.enums import HarnessFileKind


def test_catalog_lists_harness_files(tmp_path: Path) -> None:
    (tmp_path / "AGENTS.md").write_text("Be brief.\n")
    (tmp_path / "main.py").write_text("print(1)\n")

    inventory = CheckoutHarnessCatalog(tmp_path).list_harness()

    assert [(entry.path, entry.kind) for entry in inventory.entries] == [
        ("AGENTS.md", HarnessFileKind.AGENTS_INSTRUCTIONS)
    ]
