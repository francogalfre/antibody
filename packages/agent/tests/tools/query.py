from antibody.agent.tools.query import normalize_skill_query


def test_query_is_lowercased_filtered_and_collapsed() -> None:
    assert normalize_skill_query("  Type   HINTS!! for_python-3 ") == "type hints forpython-3"


def test_query_is_capped_without_a_trailing_space() -> None:
    query = normalize_skill_query("word " * 40)

    assert len(query) <= 64
    assert not query.endswith(" ")
