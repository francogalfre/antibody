from antibody.sources.grouping.label import extract_first_sentence
from antibody.sources.grouping.limits import LABEL_MAXIMUM_LENGTH_IN_CHARACTERS


def test_first_sentence_is_taken_without_markdown_emphasis() -> None:
    assert extract_first_sentence("**Use `logger`.** Then explain more.") == "Use logger."


def test_file_names_do_not_end_the_sentence() -> None:
    assert extract_first_sentence("Rename total.py before merging. Done.") == (
        "Rename total.py before merging."
    )


def test_long_sentences_are_truncated() -> None:
    assert len(extract_first_sentence("word " * 100)) <= LABEL_MAXIMUM_LENGTH_IN_CHARACTERS
