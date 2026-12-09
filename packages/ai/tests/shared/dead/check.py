from antibody.ai.engineer.schema import EngineerDependencies
from antibody.ai.shared.dead.check import find_dead_change_reason
from antibody.contracts.patch.enums import PatchAction
from antibody.contracts.patch.schema import Patch, PatchFile


def build_file(path: str, content: str) -> PatchFile:
    return PatchFile(path=path, action=PatchAction.CREATE, content=content, reason="Test.")


def build_patch_of(allowed_patch: Patch, *files: PatchFile) -> Patch:
    return allowed_patch.model_copy(update={"files": files})


def test_a_patch_of_only_blank_files_is_dead(
    dependencies: EngineerDependencies, allowed_patch: Patch
) -> None:
    patch = build_patch_of(allowed_patch, build_file("AGENTS.md", "  \n"))

    assert find_dead_change_reason(dependencies.repository_reader, patch) is not None


def test_a_patch_with_real_content_is_alive(
    dependencies: EngineerDependencies, allowed_patch: Patch
) -> None:
    assert find_dead_change_reason(dependencies.repository_reader, allowed_patch) is None


def test_an_ast_grep_configuration_pointing_at_a_missing_directory_is_dead(
    dependencies: EngineerDependencies, allowed_patch: Patch
) -> None:
    patch = build_patch_of(allowed_patch, build_file("sgconfig.yml", "ruleDirs:\n  - rules\n"))

    reason = find_dead_change_reason(dependencies.repository_reader, patch)

    assert reason is not None
    assert "rules" in reason


def test_an_ast_grep_configuration_with_its_rules_in_the_patch_is_alive(
    dependencies: EngineerDependencies, allowed_patch: Patch
) -> None:
    patch = build_patch_of(
        allowed_patch,
        build_file("sgconfig.yml", "ruleDirs:\n  - rules\n"),
        build_file("rules/no-any.yml", "id: no-any\nlanguage: ts\nrule:\n  pattern: any\n"),
    )

    assert find_dead_change_reason(dependencies.repository_reader, patch) is None


def test_an_ast_grep_configuration_without_rule_directories_has_zero_rules(
    dependencies: EngineerDependencies, allowed_patch: Patch
) -> None:
    patch = build_patch_of(allowed_patch, build_file("sgconfig.yml", "ruleDirs: []\n"))

    reason = find_dead_change_reason(dependencies.repository_reader, patch)

    assert reason is not None
    assert "zero rules" in reason


def test_a_semgrep_configuration_without_rules_is_dead(
    dependencies: EngineerDependencies, allowed_patch: Patch
) -> None:
    patch = build_patch_of(allowed_patch, build_file(".semgrep.yml", "rules: []\n"))

    assert find_dead_change_reason(dependencies.repository_reader, patch) is not None


def test_a_semgrep_configuration_with_a_rule_is_alive(
    dependencies: EngineerDependencies, allowed_patch: Patch
) -> None:
    text = "rules:\n  - id: no-eval\n    pattern: eval(...)\n    message: x\n    severity: ERROR\n"
    patch = build_patch_of(allowed_patch, build_file(".semgrep.yml", text))

    assert find_dead_change_reason(dependencies.repository_reader, patch) is None


def test_an_eslint_configuration_importing_a_missing_rule_file_is_dead(
    dependencies: EngineerDependencies, allowed_patch: Patch
) -> None:
    text = 'import rule from "./eslint-rules/no-any";\nexport default [];\n'
    patch = build_patch_of(allowed_patch, build_file("eslint.config.js", text))

    reason = find_dead_change_reason(dependencies.repository_reader, patch)

    assert reason is not None
    assert "./eslint-rules/no-any" in reason


def test_an_eslint_configuration_importing_a_rule_file_of_the_patch_is_alive(
    dependencies: EngineerDependencies, allowed_patch: Patch
) -> None:
    text = 'import rule from "./eslint-rules/no-any";\nexport default [];\n'
    patch = build_patch_of(
        allowed_patch,
        build_file("eslint.config.js", text),
        build_file("eslint-rules/no-any.js", "export default {};\n"),
    )

    assert find_dead_change_reason(dependencies.repository_reader, patch) is None


def test_globs_in_an_eslint_configuration_are_not_references(
    dependencies: EngineerDependencies, allowed_patch: Patch
) -> None:
    text = 'export default [{ files: ["./src/**/*.ts"] }];\n'
    patch = build_patch_of(allowed_patch, build_file("eslint.config.js", text))

    assert find_dead_change_reason(dependencies.repository_reader, patch) is None
