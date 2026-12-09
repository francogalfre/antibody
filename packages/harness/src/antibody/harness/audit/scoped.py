from pathlib import PurePosixPath

from antibody.contracts.harness.enums import HarnessFileKind
from antibody.harness.audit.limits import EVIDENCE_PATH_LIMIT
from antibody.harness.audit.patterns import (
    MINIMUM_AREAS_FOR_SCOPED_RULES,
    MONOREPO_AREA_DEPTH,
    MONOREPO_CONTAINER_NAMES,
    NESTED_PATH_DEPTH,
)
from antibody.harness.audit.schema import AuditInput, RuleOutcome
from antibody.harness.language.registry import LANGUAGE_BY_EXTENSION

SCOPED_RULE_KINDS = frozenset(
    {HarnessFileKind.CLAUDE_RULE, HarnessFileKind.CURSOR_RULE, HarnessFileKind.WINDSURF_RULE}
)
NESTED_INSTRUCTION_KINDS = frozenset(
    {HarnessFileKind.AGENTS_INSTRUCTIONS, HarnessFileKind.CLAUDE_INSTRUCTIONS}
)


def _find_area(relative_path: str) -> str | None:
    parts = PurePosixPath(relative_path).parts
    extension = PurePosixPath(relative_path).suffix.removeprefix(".").lower()

    if len(parts) < NESTED_PATH_DEPTH or extension not in LANGUAGE_BY_EXTENSION:
        return None

    if parts[0] in MONOREPO_CONTAINER_NAMES and len(parts) > MONOREPO_AREA_DEPTH:
        return f"{parts[0]}/{parts[1]}"

    return parts[0]


def _list_areas(audit_input: AuditInput) -> frozenset[str]:
    areas = (_find_area(path) for path in audit_input.repository_paths)

    return frozenset(area for area in areas if area is not None)


def evaluate_scoped_rules_exist(audit_input: AuditInput) -> RuleOutcome:
    """Check that a repository with several code areas has scoped rules or nested instructions."""
    areas = _list_areas(audit_input)

    if len(areas) < MINIMUM_AREAS_FOR_SCOPED_RULES:
        return RuleOutcome(
            is_passing=True, detail="The repository has too few code areas to need scoped rules."
        )

    scoped_paths = tuple(
        file.path
        for file in audit_input.harness_files
        if file.kind in SCOPED_RULE_KINDS
        or (file.kind in NESTED_INSTRUCTION_KINDS and "/" in file.path)
    )

    if scoped_paths:
        return RuleOutcome(
            is_passing=True,
            detail="Path-scoped rules or nested instructions exist.",
            evidence_paths=scoped_paths[:EVIDENCE_PATH_LIMIT],
        )

    return RuleOutcome(
        is_passing=False,
        detail=f"The repository has {len(areas)} code areas and no path-scoped rule or nested"
        " instruction file, so every convention is loaded for every edit.",
    )
