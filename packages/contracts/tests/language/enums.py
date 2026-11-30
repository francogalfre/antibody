from antibody.contracts.language.enums import Language


def test_language_covers_mainstream_languages_and_a_fallback() -> None:
    values = {language.value for language in Language}

    assert {"typescript", "python", "go", "rust", "other"} <= values
