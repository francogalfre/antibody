from antibody.action.steps.publish.branch import build_branch_name
from antibody.action.testing.builders import build_group, build_patch
from antibody.contracts.patch.enums import RunMode


def test_an_upkeep_patch_uses_the_fixed_upkeep_branch() -> None:
    patch = build_patch(("AGENTS.md",), build_group((1, 2, 3)))
    upkeep = patch.model_copy(update={"mode": RunMode.UPKEEP, "group_fingerprint": None})

    assert build_branch_name(upkeep) == "antibody/harness-upkeep"
