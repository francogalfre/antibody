from antibody.ai.engineer.schema import EngineerDependencies
from antibody.ai.shared.loop.missing import find_missing_paths, find_referenced_paths
from antibody.contracts.patch.schema import Patch


def test_a_mentioned_path_missing_from_the_repository_and_the_patch_is_reported(
    dependencies: EngineerDependencies, allowed_patch: Patch
) -> None:
    patch = allowed_patch.model_copy(update={"reasoning": "Run scripts/verify/types.sh in CI."})

    assert find_missing_paths(dependencies.repository_reader, patch) == ("scripts/verify/types.sh",)


def test_a_mentioned_path_present_in_the_repository_is_not_reported(
    dependencies: EngineerDependencies, allowed_patch: Patch
) -> None:
    patch = allowed_patch.model_copy(update={"summary": "Covers src/api/users.py."})

    assert find_missing_paths(dependencies.repository_reader, patch) == ()


def test_urls_and_words_with_slashes_are_not_read_as_paths(allowed_patch: Patch) -> None:
    patch = allowed_patch.model_copy(
        update={"reasoning": "See https://example.com/docs/rules.md and/or the test/case."}
    )

    assert find_referenced_paths(patch) == ()
