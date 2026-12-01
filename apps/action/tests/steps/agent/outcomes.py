from antibody.action.cli.render import render_outcome
from antibody.action.steps.agent.outcomes import extract_patches, extract_unpublished_patches
from antibody.action.steps.publish.schema import PublishOutcome
from antibody.action.testing.builders import build_bundle, build_group, build_patch
from antibody.ai.shared.loop.reasons import BUDGET_BEFORE_REVIEW_REASON
from antibody.ai.shared.loop.schema import PatchDropped

GROUP = build_group((1, 2, 3))


def test_a_patch_dropped_after_it_was_proposed_is_kept_but_never_published() -> None:
    patch = build_patch(("AGENTS.md",), GROUP)
    outcomes = (
        PatchDropped(reasons=(BUDGET_BEFORE_REVIEW_REASON,), unpublished_patch=patch),
        PatchDropped(reasons=("The patch touches a path outside the write allowlist.",)),
    )

    unpublished = extract_unpublished_patches(outcomes)

    assert extract_patches(outcomes) == ()
    assert len(unpublished) == 1
    assert unpublished[0].patch == patch
    assert unpublished[0].reasons == (BUDGET_BEFORE_REVIEW_REASON,)


def test_a_dry_run_prints_the_unpublished_patch_with_its_reason() -> None:
    patch = build_patch(("AGENTS.md",), GROUP)
    unpublished = extract_unpublished_patches(
        (PatchDropped(reasons=(BUDGET_BEFORE_REVIEW_REASON,), unpublished_patch=patch),)
    )
    outcome = PublishOutcome(
        pull_requests=(),
        refused=(),
        report=build_bundle((), (GROUP,)).report,
        unpublished=unpublished,
    )

    text = render_outcome(outcome)

    assert "unpublished patch (never opened)" in text
    assert BUDGET_BEFORE_REVIEW_REASON in text
    assert "AGENTS.md" in text
    assert "title: Antibody: stop any in the api" in text
    assert "## 💡 In one sentence" in text
    assert "## 🧠 Why this fix" in text
