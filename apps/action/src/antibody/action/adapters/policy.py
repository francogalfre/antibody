from pathlib import Path

from antibody.contracts.harness.enums import RiskTier
from antibody.harness.allowlist.check import check_path_in_checkout
from antibody.harness.script.check import check_script_file
from antibody.harness.settings.check import check_settings_change
from antibody.harness.skill.check import check_skill_file


class CheckoutPathPolicy:
    def __init__(self, checkout_directory: Path, created_workflow_paths: frozenset[str]) -> None:
        self.checkout_directory = checkout_directory
        self.created_workflow_paths = created_workflow_paths

    def classify_path(self, path: str) -> RiskTier:
        """Give the risk tier the write allowlist assigns to a path of the checkout."""
        verdict = check_path_in_checkout(path, self.checkout_directory, self.created_workflow_paths)

        return verdict.tier

    def find_content_refusal(self, path: str, proposed_text: str | None) -> str | None:
        """Give the fixed sentence that refuses the proposed content of a path, if any."""
        current_file = self.checkout_directory / path
        current_text = current_file.read_text() if current_file.is_file() else None
        settings_verdict = check_settings_change(path, current_text, proposed_text)

        if settings_verdict.reason is not None:
            return settings_verdict.reason.value

        skill_refusal = check_skill_file(path, proposed_text)

        if skill_refusal is not None:
            return skill_refusal.value

        script_refusal = check_script_file(path, proposed_text, self.checkout_directory)

        return script_refusal.value if script_refusal is not None else None
