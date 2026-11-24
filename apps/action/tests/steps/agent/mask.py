from io import StringIO

from antibody.action.steps.agent.mask import mask_secret


def test_the_secret_is_written_as_a_github_mask_command_inside_github_actions() -> None:
    output = StringIO()

    mask_secret("sk-secret-value", output, {"GITHUB_ACTIONS": "true"})

    assert output.getvalue() == "::add-mask::sk-secret-value\n"


def test_the_secret_is_never_printed_outside_github_actions() -> None:
    output = StringIO()

    mask_secret("sk-secret-value", output, {})

    assert output.getvalue() == ""
