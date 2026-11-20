from pathlib import Path

from antibody.action.dotenv.load import load_dotenv_file


def test_variables_of_the_file_fill_the_environment(tmp_path: Path) -> None:
    (tmp_path / ".env").write_text("ANTIBODY_MODEL_PRESET=max\n", encoding="utf-8")
    environment: dict[str, str] = {}

    load_dotenv_file(tmp_path, environment)

    assert environment == {"ANTIBODY_MODEL_PRESET": "max"}


def test_variables_already_set_win_over_the_file(tmp_path: Path) -> None:
    (tmp_path / ".env").write_text("ANTIBODY_MODEL_PRESET=max\n", encoding="utf-8")
    environment = {"ANTIBODY_MODEL_PRESET": "economy"}

    load_dotenv_file(tmp_path, environment)

    assert environment == {"ANTIBODY_MODEL_PRESET": "economy"}


def test_a_missing_file_changes_nothing(tmp_path: Path) -> None:
    environment = {"EXISTING": "value"}

    load_dotenv_file(tmp_path, environment)

    assert environment == {"EXISTING": "value"}
