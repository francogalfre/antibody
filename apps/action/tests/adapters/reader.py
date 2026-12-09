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


def write_credential_files(directory: Path) -> None:
    (directory / ".env").write_text("TOKEN=hunter2\n")
    (directory / "certs").mkdir()
    (directory / "certs" / "server.pem").write_text("hunter2\n")
    (directory / "secrets").mkdir()
    (directory / "secrets" / "token.txt").write_text("hunter2\n")
    (directory / ".antibody").mkdir()
    (directory / ".antibody" / "config.yml").write_text("hunter2: true\n")


def test_credential_files_are_never_read(tmp_path: Path) -> None:
    write_credential_files(tmp_path)

    reader = build_reader(tmp_path)

    for path in (".env", "certs/server.pem", "secrets/token.txt", ".antibody/config.yml"):
        assert reader.read_file(path) is None


def test_env_example_is_still_read(tmp_path: Path) -> None:
    (tmp_path / ".env.example").write_text("TOKEN=\n")

    assert build_reader(tmp_path).read_file(".env.example") == "TOKEN=\n"


def test_search_never_returns_credential_content(tmp_path: Path) -> None:
    write_credential_files(tmp_path)
    (tmp_path / "notes.md").write_text("nothing here\n")

    hits = build_reader(tmp_path).search_code("hunter2")

    assert hits == ()


def test_files_under_a_directory_are_listed_and_escapes_are_not(tmp_path: Path) -> None:
    (tmp_path / "rules").mkdir()
    (tmp_path / "rules" / "no-any.yml").write_text("id: no-any\n")
    (tmp_path / "other.yml").write_text("x: 1\n")
    reader = build_reader(tmp_path)

    assert reader.list_files("rules") == ("rules/no-any.yml",)
    assert reader.list_files("../rules") == ()
    assert reader.list_files("missing") == ()
