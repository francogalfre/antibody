from datetime import UTC, datetime
from pathlib import Path

from antibody.action.artifact.paths import FINDINGS_FILE_NAME
from antibody.action.artifact.schema import CollectedFindings
from antibody.action.artifact.write import write_artifact
from antibody.action.steps.agent.history import apply_merged_pull_requests, record_rejected_titles
from antibody.action.steps.agent.inputs import load_agent_inputs
from antibody.action.testing.builders import NOW, build_context
from antibody.contracts.state.schema import MergedPullRequest, StateFile, TrackedRule
from antibody.memory.file.parse import parse_memory_text
from antibody.memory.rejected.check import was_topic_rejected

MERGED_AT = datetime(2026, 11, 18, tzinfo=UTC)
REJECTED_TITLE = "Antibody: stop any in the api"


def build_rule(branch_name: str) -> TrackedRule:
    return TrackedRule(
        path=".agents/rules/api.md",
        group_fingerprint="fingerprint-one",
        created_at=NOW,
        findings_before_count=3,
        findings_after_count=None,
        branch_name=branch_name,
    )


def test_a_pull_request_closed_without_merge_becomes_a_rejected_topic() -> None:
    memory = record_rejected_titles(parse_memory_text(""), (REJECTED_TITLE,))

    assert was_topic_rejected(memory, "Antibody: stop any in the api")
    assert not was_topic_rejected(memory, "Use structured logging")


def test_the_same_rejected_topic_is_recorded_once() -> None:
    once = record_rejected_titles(parse_memory_text(""), (REJECTED_TITLE,))
    twice = record_rejected_titles(once, (REJECTED_TITLE, REJECTED_TITLE))

    assert once == twice


def test_a_merged_pull_request_sets_the_merge_date_of_its_tracked_rule() -> None:
    state = StateFile(tracked_rules=(build_rule("antibody/stop-any"), build_rule("antibody/other")))
    merges = (MergedPullRequest(branch_name="antibody/stop-any", merged_at=MERGED_AT),)

    updated = apply_merged_pull_requests(state, merges)

    assert [rule.merged_at for rule in updated.tracked_rules] == [MERGED_AT, None]


def test_an_existing_merge_date_is_never_overwritten() -> None:
    rule = build_rule("antibody/stop-any").model_copy(update={"merged_at": NOW})
    state = StateFile(tracked_rules=(rule,))
    merges = (MergedPullRequest(branch_name="antibody/stop-any", merged_at=MERGED_AT),)

    assert apply_merged_pull_requests(state, merges).tracked_rules[0].merged_at == NOW


def test_the_agent_inputs_carry_rejections_in_memory_and_merges_in_state(tmp_path: Path) -> None:
    collected = CollectedFindings(
        collected_until=NOW,
        findings=(),
        open_pull_request_count=0,
        rejected_pull_request_titles=(REJECTED_TITLE,),
        merged_pull_requests=(MergedPullRequest(branch_name="antibody/x", merged_at=MERGED_AT),),
    )
    write_artifact(tmp_path, FINDINGS_FILE_NAME, collected)
    (tmp_path / ".antibody").mkdir(exist_ok=True)
    state = StateFile(tracked_rules=(build_rule("antibody/x"),))
    (tmp_path / ".antibody" / "state.json").write_text(state.model_dump_json())

    inputs = load_agent_inputs(build_context(tmp_path))

    assert was_topic_rejected(inputs.memory, REJECTED_TITLE)
    assert not was_topic_rejected(inputs.stored_memory, REJECTED_TITLE)
    assert inputs.state.tracked_rules[0].merged_at == MERGED_AT
