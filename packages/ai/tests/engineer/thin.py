from antibody.ai.engineer.messages import MISSING_ALTERNATIVES_MESSAGE
from antibody.ai.engineer.schema import StagedChanges, Submission
from antibody.ai.engineer.testing.texts import SAMPLE_REASONING, SAMPLE_SUMMARY
from antibody.ai.engineer.thin import find_thin_parts
from antibody.contracts.patch.enums import GuardrailRung, PatchAction
from antibody.contracts.patch.schema import PatchFile


def build_submission(
    summary: str = SAMPLE_SUMMARY, reasoning: str = SAMPLE_REASONING
) -> Submission:
    return Submission(
        title="Require type hints",
        summary=summary,
        reasoning=reasoning,
        rung=GuardrailRung.SCOPED_INSTRUCTION,
        evidence_urls=("https://github.com/acme/widgets/pull/1#a",),
    )


def build_staged(reason: str) -> StagedChanges:
    file = PatchFile(path="AGENTS.md", action=PatchAction.CREATE, content="x\n", reason=reason)

    return StagedChanges(files={file.path: file})


def test_a_complete_submission_has_no_thin_parts() -> None:
    assert find_thin_parts(build_staged("Adds the rule."), build_submission()) == []


def test_a_short_summary_is_sent_back_with_a_fixed_sentence() -> None:
    problems = find_thin_parts(build_staged("Adds the rule."), build_submission(summary="Short."))

    assert len(problems) == 1
    assert "plain paragraph of 80 to 800 characters" in problems[0]


def test_reasoning_without_an_alternative_is_sent_back() -> None:
    problems = find_thin_parts(
        build_staged("Adds the rule."), build_submission(reasoning="Smallest change.")
    )

    assert problems == [MISSING_ALTERNATIVES_MESSAGE]


def test_a_multi_line_file_reason_names_the_path() -> None:
    problems = find_thin_parts(build_staged("First line.\nSecond line."), build_submission())

    assert len(problems) == 1
    assert "AGENTS.md" in problems[0]
