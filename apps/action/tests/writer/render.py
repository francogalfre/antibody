from antibody.action.testing.builders import COMMENT_BODY, build_group, build_patch
from antibody.action.writer.render import build_pull_request_title, render_pull_request_body
from antibody.action.writer.schema import BodyInput
from antibody.contracts.harness.enums import RiskTier
from antibody.contracts.patch.schema import CheckResult, Patch

GROUP = build_group((1, 2, 3))


def render(patch_tier: RiskTier = RiskTier.STANDARD) -> str:
    patch = build_patch(("AGENTS.md",), GROUP, patch_tier)

    return render_pull_request_body(
        BodyInput(
            repository="acme/widgets", patch=patch, group=GROUP, cost_in_dollars=0.04, trial=None
        )
    )


def test_title_names_what_the_change_prevents() -> None:
    title = build_pull_request_title(build_patch(("AGENTS.md",), GROUP), "acme/widgets")

    assert title == "Antibody: stop any in the api"


def test_body_has_the_recurrence_sentence_with_counts_and_sources() -> None:
    assert "appeared in 3 pull requests (CodeRabbit (3))" in render()


def test_evidence_is_links_built_from_ids_and_urls() -> None:
    body = render()

    assert "[#1](https://github.com/acme/widgets/pull/1#rf1)" in body
    assert "[#3](https://github.com/acme/widgets/pull/3#rf3)" in body


def test_body_never_carries_comment_text() -> None:
    assert COMMENT_BODY not in render()


def test_body_lists_changes_cost_and_plain_instructions() -> None:
    body = render()

    assert "- `AGENTS.md` (create, 1 line): New scoped rule." in body
    assert "Run cost" not in body
    assert "revert the merge commit" in body
    assert "/antibody" not in body
    assert "close the pull request without merging" in body


def render_patch(patch: Patch) -> str:
    return render_pull_request_body(
        BodyInput(
            repository="acme/widgets", patch=patch, group=GROUP, cost_in_dollars=0.0, trial=None
        )
    )


def test_a_patch_without_check_results_says_it_was_not_run_in_the_agent_job() -> None:
    body = render()

    assert "Not run in the agent job" in body
    assert "has not been executed yet" in body
    assert "No check ran" not in body


def test_a_patch_with_check_results_does_not_claim_it_was_not_run() -> None:
    patch = build_patch(("AGENTS.md",), GROUP).model_copy(
        update={"check_results": (CheckResult(command="lint", is_passing=True, output_excerpt=""),)}
    )

    body = render_patch(patch)

    assert "- `lint`: passed" in body
    assert "Not run in the agent job" not in body


def test_notes_become_a_not_fixed_section() -> None:
    patch = build_patch(("AGENTS.md",), GROUP).model_copy(
        update={"report_only_notes": ("formatter_configured: needs a new dependency.",)}
    )

    body = render_patch(patch)

    assert "## 🚧 Not fixed and why\n\n- formatter_configured: needs a new dependency." in body


def test_no_notes_still_answers_the_not_fixed_section() -> None:
    assert "## 🚧 Not fixed and why\n\nNo harness problem was left out of this change" in render()


def test_sensitive_patch_explains_the_risk() -> None:
    assert "Read every file below line by line" in render(RiskTier.SENSITIVE)
