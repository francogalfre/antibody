from antibody.ai.engineer.change import find_change_problem
from antibody.ai.engineer.messages import NO_OP_REASON, WHOLE_REWRITE_REASON
from antibody.contracts.patch.enums import PatchAction
from antibody.contracts.patch.schema import PatchFile

LONG_FILE = "\n".join(f"rule {number}" for number in range(30))


def build_replace(content: str) -> PatchFile:
    return PatchFile(path="AGENTS.md", action=PatchAction.REPLACE, content=content, reason="Test.")


def test_identical_content_is_a_no_op() -> None:
    assert find_change_problem(LONG_FILE, build_replace(LONG_FILE + "\n")) == NO_OP_REASON


def test_a_section_edit_of_a_long_file_is_allowed() -> None:
    assert find_change_problem(LONG_FILE, build_replace(LONG_FILE + "\nrule new")) is None


def test_dropping_most_lines_of_a_long_file_is_a_whole_rewrite() -> None:
    assert (
        find_change_problem(LONG_FILE, build_replace("rule 1\nbrand new")) == WHOLE_REWRITE_REASON
    )


def test_a_new_file_is_never_a_problem() -> None:
    assert find_change_problem(None, build_replace("anything")) is None


def test_a_short_file_may_be_replaced() -> None:
    assert find_change_problem("a\nb", build_replace("c\nd")) is None
