import pytest
from pydantic_ai import ModelRetry, RunContext
from pydantic_ai.models.test import TestModel
from pydantic_ai.usage import RunUsage

from antibody.ai.engineer.schema import EngineerDependencies, Submission
from antibody.ai.engineer.stage import stage_file
from antibody.ai.engineer.submit import submit_changes
from antibody.ai.engineer.testing.texts import (
    SAMPLE_AGENT_AFTER,
    SAMPLE_AGENT_BEFORE,
    SAMPLE_REASONING,
    SAMPLE_SUMMARY,
)
from antibody.contracts.patch.enums import GuardrailRung, PatchAction
from antibody.contracts.patch.schema import PatchFile


def build_submission(evidence_url: str) -> Submission:
    return Submission(
        title="Require type hints",
        summary=SAMPLE_SUMMARY,
        reasoning=SAMPLE_REASONING,
        agent_before=SAMPLE_AGENT_BEFORE,
        agent_after=SAMPLE_AGENT_AFTER,
        rung=GuardrailRung.SCOPED_INSTRUCTION,
        evidence_urls=(evidence_url,),
    )


@pytest.fixture
def run_context(dependencies: EngineerDependencies) -> RunContext[EngineerDependencies]:
    return RunContext(deps=dependencies, model=TestModel(), usage=RunUsage())


def stage_agents_file(dependencies: EngineerDependencies) -> None:
    change = PatchFile(
        path="AGENTS.md", action=PatchAction.REPLACE, content="Use hints.", reason="Covers api."
    )

    stage_file(dependencies, change)


def test_submit_with_nothing_staged_is_sent_back(
    run_context: RunContext[EngineerDependencies],
) -> None:
    with pytest.raises(ModelRetry):
        submit_changes(run_context, build_submission("https://example.test/comment/1"))


def test_submit_with_invented_evidence_is_sent_back(
    run_context: RunContext[EngineerDependencies],
) -> None:
    stage_agents_file(run_context.deps)

    with pytest.raises(ModelRetry):
        submit_changes(run_context, build_submission("https://example.test/invented"))


def test_submit_builds_a_patch_from_the_staged_files(
    run_context: RunContext[EngineerDependencies],
) -> None:
    stage_agents_file(run_context.deps)

    patch = submit_changes(run_context, build_submission("https://example.test/comment/1"))

    assert patch.group_fingerprint == "fingerprint-1"
    assert [file.path for file in patch.files] == ["AGENTS.md"]
    assert patch.agent_before == SAMPLE_AGENT_BEFORE
    assert patch.agent_after == SAMPLE_AGENT_AFTER


def test_not_fixed_items_become_notes_of_the_patch(
    run_context: RunContext[EngineerDependencies],
) -> None:
    stage_agents_file(run_context.deps)
    submission = build_submission("https://example.test/comment/1").model_copy(
        update={"not_fixed": ("formatter_configured: needs a new dependency.",)}
    )

    patch = submit_changes(run_context, submission)

    assert patch.report_only_notes == ("formatter_configured: needs a new dependency.",)
