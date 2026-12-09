from antibody.ai.engineer.compose import compose_patch_file
from antibody.contracts.patch.enums import PatchAction
from antibody.contracts.patch.schema import PatchFile


def test_valid_arguments_become_a_file_change() -> None:
    change = compose_patch_file("AGENTS.md", PatchAction.REPLACE, "# x\n", "Covers.")

    assert isinstance(change, PatchFile)
    assert change.path == "AGENTS.md"


def test_a_replace_without_content_names_the_missing_content() -> None:
    message = compose_patch_file("AGENTS.md", PatchAction.REPLACE, None, "Covers.")

    assert isinstance(message, str)
    assert "content" in message
    assert "action (create, replace or delete)" in message


def test_a_delete_with_content_is_refused_with_the_reason() -> None:
    message = compose_patch_file("AGENTS.md", PatchAction.DELETE, "text", "Stale.")

    assert isinstance(message, str)
    assert "delete" in message


def test_a_json_escaped_string_is_decoded() -> None:
    change = compose_patch_file("AGENTS.md", PatchAction.CREATE, '"# a\\n\\nb\\n"', "Covers.")

    assert isinstance(change, PatchFile)
    assert change.content == "# a\n\nb\n"


def test_a_stray_leading_quote_is_removed() -> None:
    change = compose_patch_file("AGENTS.md", PatchAction.CREATE, '"Read the rules.', "Covers.")

    assert isinstance(change, PatchFile)
    assert change.content == "Read the rules."


def test_text_that_quotes_a_word_is_kept() -> None:
    change = compose_patch_file("AGENTS.md", PatchAction.CREATE, 'Say "yes" always.', "Covers.")

    assert isinstance(change, PatchFile)
    assert change.content == 'Say "yes" always.'
