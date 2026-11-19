from pathlib import Path

from antibody.action.adapters.limits import SEARCH_HITS_MAX_COUNT
from antibody.action.adapters.reader import CheckoutRepositoryReader
from antibody.trial.command.fake import ScriptedCommandRunner
from antibody.trial.command.schema import CommandOutcome


def build_reader(
    directory: Path, runner: ScriptedCommandRunner | None = None
) -> CheckoutRepositoryReader:
    return CheckoutRepositoryReader(directory, runner or ScriptedCommandRunner())


def test_regular_file_is_read(tmp_path: Path) -> None:
    (tmp_path / "notes.md").write_text("hello\n")

    assert build_reader(tmp_path).read_file("notes.md") == "hello\n"


def test_parent_directory_escape_is_not_read(tmp_path: Path) -> None:
    checkout = tmp_path / "checkout"
    checkout.mkdir()
    (tmp_path / "secret.txt").write_text("secret")

    assert build_reader(checkout).read_file("../secret.txt") is None


def test_symlink_is_not_followed(tmp_path: Path) -> None:
    checkout = tmp_path / "checkout"
    checkout.mkdir()
    (tmp_path / "secret.txt").write_text("secret")
    (checkout / "link.txt").symlink_to(tmp_path / "secret.txt")

    assert build_reader(checkout).read_file("link.txt") is None


def test_search_finds_lines_ignoring_case(tmp_path: Path) -> None:
    (tmp_path / "a.py").write_text("x = 1\nValue = any\n")

    hits = build_reader(tmp_path).search_code("value")

    assert [(hit.path, hit.line) for hit in hits] == [("a.py", 2)]


def test_search_is_bounded_by_the_hit_limit(tmp_path: Path) -> None:
    (tmp_path / "a.txt").write_text("match\n" * (SEARCH_HITS_MAX_COUNT * 3))

    hits = build_reader(tmp_path).search_code("match")

    assert len(hits) == SEARCH_HITS_MAX_COUNT


def test_search_never_follows_a_symlinked_directory(tmp_path: Path) -> None:
    checkout = tmp_path / "checkout"
    checkout.mkdir()
    outside = tmp_path / "outside"
    outside.mkdir()
    (outside / "leak.txt").write_text("match\n")
    (checkout / "linked").symlink_to(outside)

    assert build_reader(checkout).search_code("match") == ()


def test_history_names_files_that_change_with_the_focus_path(tmp_path: Path) -> None:
    log_output = "\x1ea.py\nb.py\n\x1ea.py\nb.py\n"
    runner = ScriptedCommandRunner(
        [
            CommandOutcome(
                exit_code=0, standard_output=log_output, standard_error="", is_timed_out=False
            )
        ]
    )

    changes = build_reader(tmp_path, runner).read_history("a.py")

    assert [(change.path, change.changed_together_count) for change in changes] == [("b.py", 2)]
