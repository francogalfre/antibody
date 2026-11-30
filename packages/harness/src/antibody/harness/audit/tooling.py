from antibody.contracts.harness.enums import HarnessFileKind
from antibody.contracts.tool.enums import ToolCategory, ToolName
from antibody.harness.audit.kinds import FORMATTING_TOOLS
from antibody.harness.audit.language import (
    describe_expected_tools,
    find_signal_paths,
    is_category_built_in,
    select_counted_tools,
    select_primary_languages,
)
from antibody.harness.audit.patterns import ROOT_PYPROJECT
from antibody.harness.audit.pyproject import load_root_pyproject
from antibody.harness.audit.schema import AuditInput, RuleOutcome
from antibody.harness.audit.select import build_outcome, select_files, select_tools_in_category
from antibody.harness.language.registry import PACKS, STRICT_LANGUAGES
from antibody.harness.manifest.typescript import parse_typescript_configuration

STRICT_PYRIGHT_MODE = "strict"


def _find_strict_typescript_paths(audit_input: AuditInput) -> tuple[str, ...]:
    files = select_files(audit_input, frozenset({HarnessFileKind.TYPE_CONFIGURATION}))

    return tuple(
        file.path
        for file in files
        if parse_typescript_configuration(file.content).compiler_options.is_strict
    )


def _find_strict_python_paths(audit_input: AuditInput) -> tuple[str, ...]:
    manifest = load_root_pyproject(audit_input)

    if manifest is None:
        return ()

    is_pyright_strict = (
        manifest.tool.pyright is not None
        and manifest.tool.pyright.type_checking_mode == STRICT_PYRIGHT_MODE
    )
    is_mypy_strict = manifest.tool.mypy is not None and manifest.tool.mypy.is_strict

    return (ROOT_PYPROJECT,) if is_pyright_strict or is_mypy_strict else ()


def _find_strictness_signal_paths(audit_input: AuditInput) -> tuple[str, ...]:
    signals = tuple(signal for pack in PACKS for signal in pack.strictness_signals)

    return find_signal_paths(audit_input, signals)


def evaluate_strict_types(audit_input: AuditInput) -> RuleOutcome:
    """Check that the type checker of each detected language runs in strict mode.

    Covers TypeScript, Python, PHP (PHPStan level, Psalm error level), Dart
    (analysis options) and C# (nullable, warnings as errors). Languages with a strict
    compiler by default need nothing.
    """
    evidence_paths = (
        _find_strict_typescript_paths(audit_input)
        + _find_strict_python_paths(audit_input)
        + _find_strictness_signal_paths(audit_input)
    )
    needing_strictness = sorted(
        language.value for language in audit_input.languages & STRICT_LANGUAGES
    )
    is_strict_by_default = len(select_primary_languages(audit_input)) > 0 and not needing_strictness

    if is_strict_by_default and not evidence_paths:
        return RuleOutcome(
            is_passing=True,
            detail="The detected languages are checked strictly by their compiler.",
        )

    return build_outcome(
        evidence_paths,
        "Strict type checking is configured.",
        "No strict type configuration was found for: "
        + (", ".join(needing_strictness) or "any detected language")
        + ".",
    )


def evaluate_enforced_boundaries(audit_input: AuditInput) -> RuleOutcome:
    """Check that a boundary tool or boundary rules are configured for any language."""
    files = select_files(audit_input, frozenset({HarnessFileKind.BOUNDARY_CONFIGURATION}))
    tools = select_tools_in_category(audit_input, ToolCategory.BOUNDARY_CHECKER)
    signals = tuple(signal for pack in PACKS for signal in pack.boundary_signals)
    paths = (
        tuple(file.path for file in files)
        + tuple(tool.evidence_path for tool in tools)
        + find_signal_paths(audit_input, signals)
    )
    manifest = load_root_pyproject(audit_input)

    if manifest is not None and manifest.tool.import_linter is not None:
        paths += (ROOT_PYPROJECT,)

    return build_outcome(
        tuple(dict.fromkeys(paths)),
        "Package boundaries are enforced by a tool.",
        "No boundary tool or rule was found (dependency-cruiser, import-linter, ArchUnit,"
        " Deptrac, Packwerk, depguard, cargo-deny bans or similar).",
    )


def _evaluate_category(
    audit_input: AuditInput,
    category: ToolCategory,
    noun: str,
    extra_tools: frozenset[ToolName] = frozenset(),
) -> RuleOutcome:
    tools = select_counted_tools(audit_input, category, extra_tools)
    evidence_paths = tuple(dict.fromkeys(tool.evidence_path for tool in tools))

    if not evidence_paths and is_category_built_in(audit_input, category):
        return RuleOutcome(
            is_passing=True, detail=f"The toolchain of the detected languages provides a {noun}."
        )

    return build_outcome(
        evidence_paths,
        f"A {noun} is configured.",
        f"No {noun} was found." + describe_expected_tools(audit_input, category),
    )


def evaluate_linter(audit_input: AuditInput) -> RuleOutcome:
    """Check that a linter of a detected language was found."""
    return _evaluate_category(audit_input, ToolCategory.LINTER, "linter")


def evaluate_formatter(audit_input: AuditInput) -> RuleOutcome:
    """Check that a formatter was found, or that the toolchain formats by itself."""
    return _evaluate_category(audit_input, ToolCategory.FORMATTER, "formatter", FORMATTING_TOOLS)


def evaluate_test_runner(audit_input: AuditInput) -> RuleOutcome:
    """Check that a test runner was found, or that the toolchain ships one."""
    return _evaluate_category(audit_input, ToolCategory.TEST_RUNNER, "test runner")
