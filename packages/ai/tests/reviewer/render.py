from antibody.ai.reviewer.limits import (
    REVIEW_EXCERPT_FILES_MAX_COUNT,
    REVIEW_INPUT_MAX_CHARACTERS,
    TRUNCATION_MARKER,
)
from antibody.ai.reviewer.render import render_review_request
from antibody.contracts.case.schema import CaseFile
from antibody.contracts.harness.enums import HarnessFileKind
from antibody.contracts.harness.schema import HarnessFile
from antibody.contracts.patch.schema import Patch

HARNESS_FILE_COUNT = 500
FILE_CHARACTERS = 20_000
HUGE_COMMENT_CHARACTERS = 200_000


def build_large_case_file(case_file: CaseFile) -> CaseFile:
    files = tuple(
        HarnessFile(
            path=f"docs/file{index}.md",
            kind=HarnessFileKind.AGENTS_INSTRUCTIONS,
            content="x" * FILE_CHARACTERS,
        )
        for index in range(HARNESS_FILE_COUNT)
    )

    return case_file.model_copy(update={"harness_files": files})


def test_the_message_for_a_five_hundred_file_harness_stays_bounded(
    case_file: CaseFile, allowed_patch: Patch
) -> None:
    large = build_large_case_file(case_file)

    prompt = render_review_request(large, allowed_patch)

    assert HARNESS_FILE_COUNT * FILE_CHARACTERS > 9_000_000
    assert len(prompt) < REVIEW_INPUT_MAX_CHARACTERS
    assert "440 more" in prompt
    assert prompt.count("<harness_file") <= REVIEW_EXCERPT_FILES_MAX_COUNT


def test_the_patch_is_whole_even_when_the_evidence_is_cut(
    case_file: CaseFile, allowed_patch: Patch
) -> None:
    group = case_file.group
    assert group is not None
    huge = group.findings[0].model_copy(update={"body": "y" * HUGE_COMMENT_CHARACTERS})
    large = case_file.model_copy(update={"group": group.model_copy(update={"findings": (huge,)})})

    prompt = render_review_request(large, allowed_patch)

    assert len(prompt) <= REVIEW_INPUT_MAX_CHARACTERS
    assert TRUNCATION_MARKER in prompt
    assert prompt.rstrip().endswith("</proposed_patch>")
    assert allowed_patch.title in prompt


def test_excerpts_come_from_the_files_the_patch_touches(
    case_file: CaseFile, allowed_patch: Patch
) -> None:
    prompt = render_review_request(case_file, allowed_patch)

    assert '<harness_file name="AGENTS.md">' in prompt
