import re
from collections.abc import Iterable

from antibody.contracts.language.enums import Language
from antibody.contracts.tool.enums import ToolCategory, ToolName
from antibody.contracts.tool.schema import DetectedTool
from antibody.harness.audit.limits import MAXIMUM_SIGNAL_FILES_READ
from antibody.harness.audit.schema import AuditInput
from antibody.harness.inventory.read import read_regular_text_file
from antibody.harness.language.registry import PACK_BY_TOOL, PACKS, PRIMARY_LANGUAGES, TOOL_SPECS
from antibody.harness.language.schema import TextSignal


def select_primary_languages(audit_input: AuditInput) -> frozenset[Language]:
    """Pick the detected languages whose toolchain has linters, formatters and tests."""
    return audit_input.languages & PRIMARY_LANGUAGES


def is_category_built_in(audit_input: AuditInput, category: ToolCategory) -> bool:
    """Tell whether the toolchain of every primary language already provides a category.

    Args:
        audit_input: The audit input with the detected languages.
        category: The tool category, for example the formatter.

    Returns:
        True when there is at least one primary language and each one ships the category.
    """
    languages = select_primary_languages(audit_input)

    return len(languages) > 0 and all(
        any(language in pack.languages and category in pack.built_in_categories for pack in PACKS)
        for language in languages
    )


def select_counted_tools(
    audit_input: AuditInput, category: ToolCategory, extra_tools: frozenset[ToolName]
) -> tuple[DetectedTool, ...]:
    """Pick the detected tools of a category that belong to a language toolchain.

    Cross-language helpers (shell, SQL, Docker, editor settings) are left out so they
    never stand in for a real linter or formatter.

    Args:
        audit_input: The audit input with the detected tools.
        category: The tool category to pick.
        extra_tools: Tools of other categories that also count, such as Ruff as formatter.

    Returns:
        The matching tools.
    """
    return tuple(
        tool
        for tool in audit_input.detected_tools
        if (tool.category == category or tool.name in extra_tools)
        and PACK_BY_TOOL[tool.name].is_primary
    )


def describe_expected_tools(audit_input: AuditInput, category: ToolCategory) -> str:
    """Name the tools of a category that the detected languages usually use.

    Returns:
        A sentence fragment such as " Expected for go: golangci_lint.", or an empty
        string when no primary language was detected.
    """
    languages = select_primary_languages(audit_input)
    tool_names = sorted(
        spec.tool.value
        for spec in TOOL_SPECS
        if spec.category == category and languages.intersection(PACK_BY_TOOL[spec.tool].languages)
    )

    if not tool_names:
        return ""

    language_names = ", ".join(sorted(language.value for language in languages))

    return f" Expected for {language_names}: {', '.join(tool_names)}."


def find_signal_paths(audit_input: AuditInput, signals: Iterable[TextSignal]) -> tuple[str, ...]:
    """Find files whose path and text match a text signal.

    Args:
        audit_input: The audit input with the repository paths.
        signals: Pairs of a path pattern and a text pattern.

    Returns:
        Paths that match, reading at most a fixed number of files.
    """
    compiled = tuple((re.compile(s.path_pattern), re.compile(s.text_pattern)) for s in signals)
    matching_paths: list[str] = []
    files_read = 0

    for path in audit_input.repository_paths:
        text_patterns = [text for path_pattern, text in compiled if path_pattern.fullmatch(path)]

        if not text_patterns:
            continue

        if files_read >= MAXIMUM_SIGNAL_FILES_READ:
            break

        files_read += 1
        text = read_regular_text_file(audit_input.checkout_directory, path)

        if text is not None and any(pattern.search(text) for pattern in text_patterns):
            matching_paths.append(path)

    return tuple(matching_paths)
