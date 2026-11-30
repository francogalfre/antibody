from antibody.contracts.tool.enums import ToolCategory, ToolName


def test_tool_names_are_unique_lowercase_words() -> None:
    values = [name.value for name in ToolName]

    assert len(values) == len(set(values))
    assert all(value == value.lower() for value in values)


def test_multi_language_tools_are_available() -> None:
    assert ToolName("golangci_lint")
    assert ToolName("clippy")
    assert ToolName("gemini_cli")
    assert ToolName("qodo")


def test_new_tool_categories_are_available() -> None:
    assert ToolCategory("boundary_checker")
    assert ToolCategory("security_scanner")
    assert ToolCategory("structural_search")
