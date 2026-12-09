from pathlib import Path


def write_step_output(output_path: str, name: str, value: str) -> None:
    """Append one output to the GitHub step output file, when the runner provides one."""
    if not output_path:
        return

    with Path(output_path).open("a", encoding="utf-8") as output_file:
        output_file.write(f"{name}={value}\n")
