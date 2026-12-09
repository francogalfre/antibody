from antibody.ai.engineer.case import render_case_file
from antibody.ai.engineer.messages import ALLOWLIST_TEXT, SEED_HEADING
from antibody.contracts.case.schema import CaseFile


def test_the_case_carries_the_harness_file_content_and_the_allowlist(case_file: CaseFile) -> None:
    text = render_case_file(case_file)

    assert SEED_HEADING in text
    assert "Use type hints." in text
    assert ALLOWLIST_TEXT in text
