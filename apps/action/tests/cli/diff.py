from antibody.action.cli.diff import render_unified_diff


def test_a_changed_line_shows_both_sides() -> None:
    diff = render_unified_diff("a.md", "one\ntwo\n", "one\nthree\n")

    assert "--- a/a.md" in diff
    assert "+++ b/a.md" in diff
    assert "-two" in diff
    assert "+three" in diff


def test_a_new_file_diffs_against_nothing() -> None:
    diff = render_unified_diff("new.md", None, "hello\n")

    assert "--- /dev/null" in diff
    assert "+hello" in diff


def test_a_deleted_file_diffs_to_nothing() -> None:
    diff = render_unified_diff("old.md", "bye\n", None)

    assert "+++ /dev/null" in diff
    assert "-bye" in diff
