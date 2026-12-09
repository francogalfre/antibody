from datetime import UTC, datetime

from antibody.contracts.finding.enums import FindingOrigin, FindingSource
from antibody.contracts.finding.schema import Finding
from antibody.sources.grouping.directories import infer_affected_directories


def build_finding(pull_request_number: int, path: str | None) -> Finding:
    return Finding(
        id=f"f{pull_request_number}-{path}",
        source=FindingSource.HUMAN,
        origin=FindingOrigin.REVIEW_THREAD,
        repository="acme/widgets",
        pull_request_number=pull_request_number,
        author_login="maintainer-one",
        body="Validate with zod.",
        path=path,
        line=None,
        url="https://github.com/acme/widgets/pull/1#r1",
        created_at=datetime(2026, 11, 12, tzinfo=UTC),
    )


def test_the_folders_of_the_commented_files_are_ranked_by_how_often_they_appear() -> None:
    findings = (
        build_finding(1, "apps/web/src/a.ts"),
        build_finding(2, "apps/web/src/b.ts"),
        build_finding(3, "apps/api/c.ts"),
    )

    assert infer_affected_directories(findings, {}) == ("apps/web/src", "apps/api")


def test_a_finding_without_a_path_takes_the_folders_of_its_pull_request() -> None:
    findings = (build_finding(1, None),)
    changed = {1: ("apps/web/src/form.tsx", "README.md")}

    assert infer_affected_directories(findings, changed) == ("apps/web/src",)


def test_root_files_give_no_folder() -> None:
    assert infer_affected_directories((build_finding(1, "README.md"),), {}) == ()
