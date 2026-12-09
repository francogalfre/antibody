from pathlib import Path

from antibody.action.cli.directory import build_default_output_directory
from antibody.action.cli.save import render_document, save_dry_run_documents
from antibody.action.cli.schema import DryRunDocument
from antibody.action.environment.schema import StepEnvironment
from antibody.github.publish.schema import FileChange


def build_document(*, unpublished_reasons: tuple[str, ...] = ()) -> DryRunDocument:
    return DryRunDocument(
        title="Stop untyped calls",
        body="Body text.",
        files=(
            FileChange(path="AGENTS.md", content="new line\n"),
            FileChange(path="rules/fresh.md", content="fresh\n"),
        ),
        unpublished_reasons=unpublished_reasons,
    )


def build_checkout(directory: Path) -> Path:
    checkout = directory / "checkout"
    checkout.mkdir()
    (checkout / "AGENTS.md").write_text("old line\n", encoding="utf-8")

    return checkout


def test_the_document_holds_title_body_and_a_diff_against_the_checkout(tmp_path: Path) -> None:
    text = render_document(build_document(), build_checkout(tmp_path))

    assert text.startswith("# Stop untyped calls")
    assert "Body text." in text
    assert "-old line" in text
    assert "+new line" in text
    assert "--- /dev/null" in text


def test_an_unpublished_document_says_why(tmp_path: Path) -> None:
    text = render_document(
        build_document(unpublished_reasons=("rejected by the reviewer",)),
        build_checkout(tmp_path),
    )

    assert text.startswith("Unpublished, never opened: rejected by the reviewer")


def test_each_proposed_pull_request_gets_its_own_file(tmp_path: Path) -> None:
    checkout = build_checkout(tmp_path)
    output = tmp_path / "out"

    paths = save_dry_run_documents((build_document(), build_document()), checkout, output)

    assert paths == (output / "1" / "pull-request.md", output / "2" / "pull-request.md")
    assert all(path.is_file() for path in paths)


def test_the_default_directory_sits_next_to_the_checkout(tmp_path: Path) -> None:
    environment = StepEnvironment(
        GITHUB_REPOSITORY="owner/coop", GITHUB_WORKSPACE=tmp_path / "coop"
    )

    directory = build_default_output_directory(environment)

    assert directory == tmp_path.resolve() / "coop-antibody-dryrun"
