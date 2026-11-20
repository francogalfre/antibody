import pytest

from antibody.action.adapters.checker import RefusingCheckRunner
from antibody.ai.engineer.enums import CheckKind


@pytest.mark.parametrize("check_kind", list(CheckKind))
def test_every_check_is_refused_without_running_anything(check_kind: CheckKind) -> None:
    outcome = RefusingCheckRunner().run_check(check_kind)

    assert outcome.result is None
    assert outcome.refusal_reason is not None
    assert check_kind.value in outcome.refusal_reason
    assert "not executed" in outcome.refusal_reason
