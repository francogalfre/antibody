from antibody.action.dotenv.parse import parse_dotenv_text


def test_assignments_comments_exports_and_quotes_are_read() -> None:
    text = "\n".join(
        [
            "# a comment",
            "",
            "ANTIBODY_MODEL_KEY=placeholder",
            "export ANTIBODY_DECISION_KEY='quoted value'",
            'ANTIBODY_READER_MODEL = "openrouter:anthropic/claude-haiku-5.5"',
            "not an assignment",
            "=missing_name",
        ]
    )

    assert parse_dotenv_text(text) == {
        "ANTIBODY_MODEL_KEY": "placeholder",
        "ANTIBODY_DECISION_KEY": "quoted value",
        "ANTIBODY_READER_MODEL": "openrouter:anthropic/claude-haiku-5.5",
    }


def test_the_value_keeps_equals_signs_after_the_first() -> None:
    assert parse_dotenv_text("TOKEN=a=b=c") == {"TOKEN": "a=b=c"}


def test_a_later_line_wins_over_an_earlier_one() -> None:
    assert parse_dotenv_text("NAME=first\nNAME=second") == {"NAME": "second"}
