from antibody.ai.reviewer.cited import cut_around_line

NUMBERED_LINES = "\n".join(f"line {number}" for number in range(1, 101))


def test_the_excerpt_quotes_the_lines_around_the_cited_line() -> None:
    lines = cut_around_line(NUMBERED_LINES, 50).splitlines()

    assert lines[0] == "30: line 30"
    assert lines[-1] == "70: line 70"


def test_without_a_cited_line_the_excerpt_starts_at_the_top_of_the_file() -> None:
    lines = cut_around_line(NUMBERED_LINES, None).splitlines()

    assert lines[0] == "1: line 1"
    assert lines[-1] == "21: line 21"
