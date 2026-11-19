from antibody.action.testing.builders import COMMENT_BODY, build_group, build_patch
from antibody.action.writer.neutralize import neutralize_text
from antibody.action.writer.render import build_pull_request_title, render_pull_request_body
from antibody.action.writer.schema import BodyInput
from antibody.contracts.harness.enums import RiskTier

GROUP = build_group((1, 2, 3))


def render(patch_tier: RiskTier = RiskTier.STANDARD) -> str:
    patch = build_patch(("AGENTS.md",), GROUP, patch_tier)

    return render_pull_request_body(
        BodyInput(
            repository="acme/widgets", patch=patch, group=GROUP, cost_in_dollars=0.04, trial=None
        )
    )


def test_title_names_what_the_change_prevents() -> None:
    title = build_pull_request_title(build_patch(("AGENTS.md",), GROUP))

    assert title == "Antibody: stop any in the api"


def test_body_has_the_recurrence_sentence_with_counts_and_sources() -> None:
    assert "appeared in 3 pull requests: CodeRabbit (3)" in render()


def test_evidence_is_links_built_from_ids_and_urls() -> None:
    body = render()

    assert "[#1](https://github.com/acme/widgets/pull/1#rf1)" in body
    assert "[#3](https://github.com/acme/widgets/pull/3#rf3)" in body


def test_body_never_carries_comment_text() -> None:
    assert COMMENT_BODY not in render()


def test_body_lists_changes_cost_revert_and_commands() -> None:
    body = render()

    assert "- `AGENTS.md` (create, 1 lines): New scoped rule." in body
    assert "Run cost: USD 0.04" in body
    assert "revert the merge commit" in body
    assert "`/antibody why`" in body
    assert "`/antibody ignore`" in body
    assert "`/antibody smaller`" in body


def test_sensitive_patch_explains_the_risk() -> None:
    assert "Read every file below line by line" in render(RiskTier.SENSITIVE)


def test_foreign_links_images_and_mentions_are_neutralized() -> None:
    text = "See https://evil.example/x and ![p](https://evil.example/p.png) cc @octocat"

    cleaned = neutralize_text(text)

    assert "evil.example" not in cleaned
    assert "@octocat" not in cleaned


def test_github_links_are_kept() -> None:
    assert "https://github.com/acme/widgets/pull/1" in neutralize_text(
        "see https://github.com/acme/widgets/pull/1"
    )
