from pathlib import Path

from antibody.action.output.write import write_step_output


def test_an_output_is_appended_as_a_name_value_line(tmp_path: Path) -> None:
    output_file = tmp_path / "output"

    write_step_output(str(output_file), "should_run", "false")
    write_step_output(str(output_file), "other", "1")

    assert output_file.read_text() == "should_run=false\nother=1\n"


def test_nothing_is_written_without_an_output_path() -> None:
    write_step_output("", "should_run", "false")
