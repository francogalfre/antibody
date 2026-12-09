from antibody.contracts.harness.enums import HarnessFileKind
from antibody.harness.audit.patterns import (
    CHECK_COMMAND_NAMES,
    CHECK_KEYWORD_PATTERN,
    MAKE_CHECK_TARGET_PATTERN,
    ROOT_PACKAGE_MANIFEST,
    TASK_RUNNER_FILE_NAMES,
)
from antibody.harness.audit.schema import AuditInput, RuleOutcome
from antibody.harness.audit.select import build_outcome, select_files
from antibody.harness.inventory.read import read_regular_text_file
from antibody.harness.manifest.node import parse_package_manifest


def _find_package_script_paths(audit_input: AuditInput) -> tuple[str, ...]:
    text = read_regular_text_file(audit_input.checkout_directory, ROOT_PACKAGE_MANIFEST)

    if text is None:
        return ()

    scripts = parse_package_manifest(text).scripts

    return (ROOT_PACKAGE_MANIFEST,) if any(name in scripts for name in CHECK_COMMAND_NAMES) else ()


def _find_task_runner_paths(audit_input: AuditInput) -> tuple[str, ...]:
    paths: list[str] = []

    for file_name in TASK_RUNNER_FILE_NAMES:
        if not (audit_input.checkout_directory / file_name).is_file():
            continue

        text = read_regular_text_file(audit_input.checkout_directory, file_name)

        if text is not None and MAKE_CHECK_TARGET_PATTERN.search(text):
            paths.append(file_name)

    return tuple(paths)


def evaluate_one_check_command(audit_input: AuditInput) -> RuleOutcome:
    """Check for one check command: a root package script, a make target or a check script."""
    scripts = select_files(audit_input, frozenset({HarnessFileKind.CHECK_SCRIPT}))
    evidence_paths = (
        tuple(file.path for file in scripts)
        + _find_package_script_paths(audit_input)
        + _find_task_runner_paths(audit_input)
    )

    return build_outcome(
        evidence_paths,
        "One command runs every check.",
        "No check entry point was found. Counted: a root package.json script named check, verify"
        " or validate, a Makefile or justfile target named check, verify or validate, or"
        " scripts/check.<ext> or scripts/verify.<ext> (sh, ts, js, py, mjs).",
    )


def _find_files_running_checks(audit_input: AuditInput, kind: HarnessFileKind) -> tuple[str, ...]:
    files = select_files(audit_input, frozenset({kind}))

    return tuple(file.path for file in files if CHECK_KEYWORD_PATTERN.search(file.content))


def evaluate_git_hooks_run_checks(audit_input: AuditInput) -> RuleOutcome:
    """Check that a git hook file mentions a lint, type or test command."""
    return build_outcome(
        _find_files_running_checks(audit_input, HarnessFileKind.GIT_HOOK),
        "Git hooks run the checks.",
        "No Lefthook or Husky hook that runs a lint, type or test command was found.",
    )


def evaluate_ci_runs_checks(audit_input: AuditInput) -> RuleOutcome:
    """Check that a CI workflow mentions a lint, type or test command."""
    return build_outcome(
        _find_files_running_checks(audit_input, HarnessFileKind.CI_WORKFLOW),
        "Continuous integration runs the checks.",
        "No workflow that runs a lint, type or test command was found.",
    )
