from antibody.contracts.tool.enums import ToolCategory, ToolName
from antibody.harness.language.registry import CATEGORY_BY_TOOL, PACK_BY_TOOL, TOOL_SPECS


def test_every_tool_name_has_a_category() -> None:
    assert set(CATEGORY_BY_TOOL) == set(ToolName)


def test_no_tool_is_declared_twice() -> None:
    names = [spec.tool for spec in TOOL_SPECS]

    assert len(names) == len(set(names))


def test_every_tool_belongs_to_one_pack() -> None:
    assert set(PACK_BY_TOOL) == set(ToolName)


def test_the_new_categories_are_used() -> None:
    used = set(CATEGORY_BY_TOOL.values())

    assert {
        ToolCategory.BOUNDARY_CHECKER,
        ToolCategory.SECURITY_SCANNER,
        ToolCategory.STRUCTURAL_SEARCH,
    } <= used


def test_boundary_tools_are_boundary_checkers() -> None:
    boundary_tools = {
        ToolName.IMPORT_LINTER,
        ToolName.DEPENDENCY_CRUISER,
        ToolName.ESLINT_PLUGIN_BOUNDARIES,
        ToolName.NX,
        ToolName.ARCHUNIT,
        ToolName.DEPTRAC,
        ToolName.PACKWERK,
    }

    assert all(CATEGORY_BY_TOOL[tool] == ToolCategory.BOUNDARY_CHECKER for tool in boundary_tools)
