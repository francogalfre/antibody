from io import StringIO

from antibody.action.steps.agent.mask import mask_secret


def test_the_secret_is_written_as_a_github_mask_command() -> None:
    output = StringIO()

    mask_secret("sk-secret-value", output)

    assert output.getvalue() == "::add-mask::sk-secret-value\n"
