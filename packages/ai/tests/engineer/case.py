from collections.abc import Callable

from antibody.ai.engineer.case import render_case_file, render_case_prefix
from antibody.ai.reviewer.render import render_review_prefix, render_review_request
from antibody.ai.shared.safety.evidence import render_group
from antibody.contracts.audit.schema import HarnessAudit
from antibody.contracts.case.schema import CaseFile
from antibody.contracts.finding.schema import Finding
from antibody.contracts.group.enums import FailureCause
from antibody.contracts.group.schema import Group, HarnessCoverage
from antibody.contracts.patch.enums import RunMode
from antibody.contracts.patch.schema import Patch


def build_other_case(case_file: CaseFile, finding: Finding) -> CaseFile:
    group = Group(
        id="group-2",
        fingerprint="fingerprint-2",
        label="other problem",
        findings=(finding,),
        pull_request_count=5,
    )

    return case_file.model_copy(update={"group": group})


def test_the_engineer_prefix_is_identical_across_two_cases(
    case_file: CaseFile, make_finding: Callable[[str], Finding]
) -> None:
    other = build_other_case(case_file, make_finding("finding-2"))

    first, second = render_case_file(case_file), render_case_file(other)

    assert first != second
    assert render_case_prefix(case_file) == render_case_prefix(other)
    assert first.startswith(render_case_prefix(case_file))
    assert second.startswith(render_case_prefix(other))


def test_the_reviewer_prefix_is_identical_across_two_cases(
    case_file: CaseFile, allowed_patch: Patch, make_finding: Callable[[str], Finding]
) -> None:
    other = build_other_case(case_file, make_finding("finding-2"))

    first = render_review_request(case_file, allowed_patch)
    second = render_review_request(other, allowed_patch)

    assert first != second
    assert render_review_prefix(case_file) == render_review_prefix(other)
    assert first.startswith(render_review_prefix(case_file))
    assert second.startswith(render_review_prefix(other))


def test_the_group_shows_harness_coverage_and_the_agent_share(case_file: CaseFile) -> None:
    assert case_file.group is not None
    coverage = HarnessCoverage(path="AGENTS.md", similarity=0.82, is_enforced=False)
    covered = case_file.group.model_copy(update={"harness_coverage": (coverage,)})

    text = "\n".join(render_group(covered))

    assert "AGENTS.md (similarity 0.82, prose only)" in text
    assert "Findings authored by coding agents: 0 of 1" in text


def test_the_group_shows_the_failure_cause_hint(case_file: CaseFile) -> None:
    assert case_file.group is not None
    hinted = case_file.group.model_copy(
        update={
            "failure_cause_hint": FailureCause.MISSING_CONVENTION,
            "failure_cause_reason": "No harness file mentions this.",
        }
    )

    text = "\n".join(render_group(hinted))

    assert "First guess of the cause: missing_convention. No harness file mentions this." in text


def test_the_group_lists_the_folders_a_rule_should_be_scoped_to(case_file: CaseFile) -> None:
    assert case_file.group is not None
    scoped = case_file.group.model_copy(
        update={"affected_directories": ("apps/web/src", "apps/api")}
    )

    text = "\n".join(render_group(scoped))

    assert "scope a rule to them: apps/web/src, apps/api" in text
    assert "scope a rule to them" not in "\n".join(render_group(case_file.group))


def test_the_group_without_a_hint_shows_no_cause_line(case_file: CaseFile) -> None:
    assert case_file.group is not None

    assert "First guess" not in "\n".join(render_group(case_file.group))


def test_an_audit_case_tells_the_engineer_which_agents_to_set_up(case_file: CaseFile) -> None:
    audit = HarnessAudit(
        repository="owner/name", detected_tools=(), harness_paths=(), checks=(), score=10
    )
    upkeep = case_file.model_copy(update={"mode": RunMode.UPKEEP, "group": None, "audit": audit})

    rendered = render_case_file(upkeep)

    assert "Set up each coding agent the team uses" in rendered
    assert "Set up each coding agent" not in render_case_file(case_file)
