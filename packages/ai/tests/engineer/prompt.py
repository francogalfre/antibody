from antibody.ai.engineer.paths import PROMPT_PATH

MAXIMUM_ALWAYS_ON_CHARACTERS = 14000
EM_DASH = chr(0x2014)


def test_prompt_carries_the_harness_core_and_the_improvement_duty() -> None:
    prompt = PROMPT_PATH.read_text(encoding="utf-8")

    assert "What a great harness has" in prompt
    assert "at least one real, verifiable improvement" in prompt
    assert "Never invent a path, command, script, tool or version" in prompt


def test_prompt_stays_within_the_always_on_budget() -> None:
    assert len(PROMPT_PATH.read_text(encoding="utf-8")) <= MAXIMUM_ALWAYS_ON_CHARACTERS


def test_prompt_has_no_em_dash() -> None:
    assert EM_DASH not in PROMPT_PATH.read_text(encoding="utf-8")
