from pathlib import Path

from antibody.ai.engineer.schema import HarnessEntry, HarnessInventory
from antibody.harness.detect.tools import detect_tools
from antibody.harness.inventory.scan import scan_harness_files


class CheckoutHarnessCatalog:
    def __init__(self, checkout_directory: Path) -> None:
        self.checkout_directory = checkout_directory

    def list_harness(self) -> HarnessInventory:
        """List the harness files and the tools detected in the checkout."""
        files = scan_harness_files(self.checkout_directory)

        return HarnessInventory(
            entries=tuple(HarnessEntry(path=file.path, kind=file.kind) for file in files),
            detected_tools=detect_tools(self.checkout_directory),
        )
