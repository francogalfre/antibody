"""Entry point that regenerates the committed JSON Schema files."""

from pathlib import Path

from antibody.contracts.export.write import write_schemas

SCHEMA_DIRECTORY = Path(__file__).resolve().parents[4] / "schema"


def main() -> None:
    """Write every schema into the package's `schema` directory."""
    SCHEMA_DIRECTORY.mkdir(exist_ok=True)
    write_schemas(SCHEMA_DIRECTORY)


if __name__ == "__main__":
    main()
