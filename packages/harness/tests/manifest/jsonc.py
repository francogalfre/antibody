import json

import pytest

from antibody.harness.manifest.jsonc import strip_jsonc


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ('{"a": 1} // trailing', {"a": 1}),
        ('{/* block */ "a": 1}', {"a": 1}),
        ('{"a": [1, 2,],}', {"a": [1, 2]}),
        ('{"url": "http://x//y", "b": 2}', {"url": "http://x//y", "b": 2}),
        ('{"s": "a, ]"}', {"s": "a, ]"}),
        ('{"s": "/* not a comment */"}', {"s": "/* not a comment */"}),
        ('{\n// one\n"a": 1,\n// two\n}', {"a": 1}),
    ],
)
def test_comments_and_trailing_commas_are_removed_but_strings_are_kept(
    text: str, expected: dict[str, object]
) -> None:
    assert json.loads(strip_jsonc(text)) == expected
