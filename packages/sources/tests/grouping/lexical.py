from antibody.sources.grouping.lexical import compute_stem_overlap, extract_content_stems


def test_stems_drop_stop_words_and_short_words() -> None:
    stems = extract_content_stems("No test for this change")

    assert stems == frozenset({"test"})


def test_word_forms_share_a_stem() -> None:
    assert extract_content_stems("validate") == extract_content_stems("validation")


def test_overlap_is_relative_to_the_smaller_set() -> None:
    assert compute_stem_overlap(frozenset({"test"}), frozenset({"test", "handl", "ship"})) == 1.0


def test_empty_sets_do_not_overlap() -> None:
    assert compute_stem_overlap(frozenset(), frozenset({"test"})) == 0.0
