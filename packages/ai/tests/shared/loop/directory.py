from antibody.ai.shared.loop.directory import is_antibody_directory_write
from antibody.contracts.patch.enums import PatchAction
from antibody.contracts.patch.schema import Patch, PatchFile


def build_patch_with_path(allowed_patch: Patch, path: str) -> Patch:
    change = PatchFile(path=path, action=PatchAction.REPLACE, content="x", reason="Test.")

    return allowed_patch.model_copy(update={"files": (change,)})


def test_a_state_file_write_under_antibody_is_refused(allowed_patch: Patch) -> None:
    patch = build_patch_with_path(allowed_patch, ".antibody/state.json")

    assert is_antibody_directory_write(patch)


def test_the_memory_file_is_the_one_antibody_file_the_engineer_may_change(
    allowed_patch: Patch,
) -> None:
    patch = build_patch_with_path(allowed_patch, ".antibody/memory.md")

    assert not is_antibody_directory_write(patch)
