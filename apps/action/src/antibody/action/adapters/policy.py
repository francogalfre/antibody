from pathlib import Path

from antibody.contracts.harness.enums import RiskTier
from antibody.harness.allowlist.check import check_path_in_checkout


class CheckoutPathPolicy:
    def __init__(self, checkout_directory: Path, created_workflow_paths: frozenset[str]) -> None:
        self.checkout_directory = checkout_directory
        self.created_workflow_paths = created_workflow_paths

    def classify_path(self, path: str) -> RiskTier:
        """Give the risk tier the write allowlist assigns to a path of the checkout."""
        verdict = check_path_in_checkout(path, self.checkout_directory, self.created_workflow_paths)

        return verdict.tier
