from antibody.contracts.harness.enums import HarnessFileKind
from antibody.contracts.tool.enums import ToolCategory
from antibody.harness.audit.kinds import FORMATTING_TOOLS
from antibody.harness.audit.patterns import ROOT_PYPROJECT
from antibody.harness.audit.pyproject import load_root_pyproject
from antibody.harness.audit.schema import AuditInput, RuleOutcome
from antibody.harness.audit.select import (
    build_outcome,
    select_files,
    select_tools,
    select_tools_in_category,
)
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


def evaluate_strict_types(audit_input: AuditInput) -> RuleOutcome:
    """Check that a TypeScript or Python type checker runs in strict mode."""
    evidence_paths = _find_strict_typescript_paths(audit_input) + _find_strict_python_paths(
        audit_input
    )

    return build_outcome(
        evidence_paths,
        "Strict type checking is configured.",
        "No tsconfig with strict, pyright strict mode or mypy strict was found.",
    )


def evaluate_enforced_boundaries(audit_input: AuditInput) -> RuleOutcome:
    """Check that a boundary tool (dependency-cruiser, import-linter) is configured."""
    files = select_files(audit_input, frozenset({HarnessFileKind.BOUNDARY_CONFIGURATION}))
    paths = tuple(file.path for file in files)
    manifest = load_root_pyproject(audit_input)

    if manifest is not None and manifest.tool.import_linter is not None:
        paths += (ROOT_PYPROJECT,)

    return build_outcome(
        paths,
        "Package boundaries are enforced by a tool.",
        "No dependency-cruiser or import-linter configuration was found.",
    )


def evaluate_linter(audit_input: AuditInput) -> RuleOutcome:
    """Check that a linter was detected."""
    tools = select_tools_in_category(audit_input, ToolCategory.LINTER)

    return build_outcome(
        tuple(tool.evidence_path for tool in tools),
        "A linter is configured.",
        "No ESLint, Biome, Oxlint or Ruff configuration was found.",
    )


def evaluate_formatter(audit_input: AuditInput) -> RuleOutcome:
    """Check that a formatter (Prettier, Biome or Ruff) was detected."""
    tools = select_tools(audit_input, FORMATTING_TOOLS)

    return build_outcome(
        tuple(tool.evidence_path for tool in tools),
        "A formatter is configured.",
        "No Prettier, Biome or Ruff configuration was found.",
    )


def evaluate_test_runner(audit_input: AuditInput) -> RuleOutcome:
    """Check that a test runner was detected."""
    tools = select_tools_in_category(audit_input, ToolCategory.TEST_RUNNER)

    return build_outcome(
        tuple(tool.evidence_path for tool in tools),
        "A test runner is configured.",
        "No pytest, Vitest or Jest configuration was found.",
    )
