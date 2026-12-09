from antibody.ai.shared.safety.dash import remove_em_dashes

EM_DASH = chr(0x2014)


def test_an_em_dash_becomes_a_comma() -> None:
    assert remove_em_dashes(f"stronger {EM_DASH} use a lint rule") == "stronger, use a lint rule"


def test_text_without_an_em_dash_is_unchanged() -> None:
    assert remove_em_dashes("plain text\nsecond line") == "plain text\nsecond line"
