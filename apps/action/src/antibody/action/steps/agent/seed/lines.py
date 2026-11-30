from antibody.action.steps.agent.seed.limits import LANGUAGES_MAX_COUNT, TOOLS_MAX_COUNT
from antibody.contracts.harness.schema import HarnessFile
from antibody.contracts.language.enums import Language
from antibody.contracts.tool.schema import DetectedTool


def list_language_names(languages: frozenset[Language]) -> list[str]:
    """Sort the language names and keep the first few.

    Args:
        languages: The languages detected in the checkout.

    Returns:
        At most the language cap, in alphabetical order.
    """
    return sorted(language.value for language in languages)[:LANGUAGES_MAX_COUNT]


def build_overview_lines(
    repository: str, languages: frozenset[Language], harness_files: tuple[HarnessFile, ...]
) -> tuple[str, ...]:
    """Describe the repository in a few fixed sentences.

    Args:
        repository: The `owner/name` of the repository.
        languages: The languages detected in the checkout.
        harness_files: The harness files found before Antibody ran.

    Returns:
        The lines of the Overview section.
    """
    names = ", ".join(list_language_names(languages))
    lines = [f"Repository {repository}."]

    if names:
        lines.append(f"Written in {names}.")

    lines.append(f"{len(harness_files)} harness files existed when Antibody first ran.")

    return tuple(lines)


def build_stack_lines(
    languages: frozenset[Language], detected_tools: tuple[DetectedTool, ...]
) -> tuple[str, ...]:
    """List the languages and the tools found in the checkout.

    Args:
        languages: The languages detected in the checkout.
        detected_tools: The reviewers, linters, checkers and other tools detected.

    Returns:
        The lines of the Stack section, within its budget.
    """
    language_lines = [f"Language: {name}." for name in list_language_names(languages)]
    tool_lines = [
        f"Tool: {tool.name.value} ({tool.category.value}), seen in {tool.evidence_path}."
        for tool in detected_tools[:TOOLS_MAX_COUNT]
    ]

    return (*language_lines, *tool_lines)
