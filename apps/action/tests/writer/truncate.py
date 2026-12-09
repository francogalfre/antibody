from antibody.action.writer.truncate import truncate_at_word_boundary


def test_text_that_fits_is_unchanged() -> None:
    assert truncate_at_word_boundary("short title", 60) == "short title"


def test_a_long_title_is_cut_at_the_last_whole_word() -> None:
    title = "Antibody: stop discarding error returns in the request handlers"

    cut = truncate_at_word_boundary(title, 40)

    assert cut == "Antibody: stop discarding error returns"
    assert title.startswith(cut)


def test_a_cut_that_lands_on_a_space_keeps_every_word() -> None:
    assert truncate_at_word_boundary("one two three", 7) == "one two"


def test_one_long_word_is_cut_hard() -> None:
    assert truncate_at_word_boundary("abcdefghij", 4) == "abcd"
