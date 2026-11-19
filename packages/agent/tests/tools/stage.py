from antibody.agent.tools.paths import MEMORY_PATH
from antibody.agent.tools.schema import EngineerDependencies
from antibody.agent.tools.stage import find_highest_tier, stage_file
from antibody.contracts.harness.enums import RiskTier
from antibody.contracts.patch.enums import PatchAction
from antibody.contracts.patch.schema import PatchFile


def build_change(path: str, content: str = "Use type hints.") -> PatchFile:
    return PatchFile(path=path, action=PatchAction.REPLACE, content=content, reason="Covers api.")


def test_never_paths_are_refused_and_nothing_is_staged(dependencies: EngineerDependencies) -> None:
    outcomes = [
        stage_file(dependencies, build_change(path)) for path in (".github/workflows/x.yml", ".env")
    ]

    assert all(not outcome.is_staged for outcome in outcomes)
    assert all(outcome.risk_tier is RiskTier.NEVER for outcome in outcomes)
    assert dependencies.staged.files == {}


def test_report_only_path_is_refused_with_a_note(dependencies: EngineerDependencies) -> None:
    outcome = stage_file(dependencies, build_change(".mcp.json"))

    assert not outcome.is_staged
    assert outcome.risk_tier is RiskTier.REPORT_ONLY
    assert dependencies.staged.files == {}
    assert dependencies.staged.report_only_notes == [".mcp.json: Covers api."]


def test_sensitive_path_is_staged_and_sets_the_highest_tier(
    dependencies: EngineerDependencies,
) -> None:
    outcome = stage_file(dependencies, build_change("lefthook.yml"))

    assert outcome.is_staged
    assert find_highest_tier(dependencies.staged) is RiskTier.SENSITIVE


def test_standard_file_cannot_join_a_sensitive_patch(dependencies: EngineerDependencies) -> None:
    stage_file(dependencies, build_change("lefthook.yml"))

    outcome = stage_file(dependencies, build_change("AGENTS.md"))

    assert not outcome.is_staged
    assert list(dependencies.staged.files) == ["lefthook.yml"]


def test_memory_file_may_join_a_sensitive_patch(dependencies: EngineerDependencies) -> None:
    stage_file(dependencies, build_change("lefthook.yml"))

    outcome = stage_file(dependencies, build_change(MEMORY_PATH))

    assert outcome.is_staged
    assert find_highest_tier(dependencies.staged) is RiskTier.SENSITIVE


def test_patch_over_the_line_limit_is_refused(dependencies: EngineerDependencies) -> None:
    outcome = stage_file(dependencies, build_change("AGENTS.md", "line\n" * 700))

    assert not outcome.is_staged
