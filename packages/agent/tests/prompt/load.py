from antibody.agent.prompt.load import load_critic_prompt, load_proposer_prompt


def test_proposer_prompt_holds_the_write_rules() -> None:
    prompt = load_proposer_prompt()

    assert "## Fix ladder" in prompt
    assert "## Untrusted data" in prompt
    assert "## Memory" in prompt


def test_critic_prompt_holds_the_checklist() -> None:
    assert "verbatim" in load_critic_prompt()
