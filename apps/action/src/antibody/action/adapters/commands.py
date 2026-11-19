from pathlib import Path

from antibody.agent.tools.enums import CheckKind
from antibody.harness.inventory.read import read_regular_text_file
from antibody.harness.manifest.node import parse_package_manifest

PACKAGE_MANIFEST_NAME = "package.json"

SCRIPT_RUNNERS = (
    ("bun.lock", "bun run"),
    ("bun.lockb", "bun run"),
    ("pnpm-lock.yaml", "pnpm run"),
    ("yarn.lock", "yarn run"),
    ("package-lock.json", "npm run"),
)

SCRIPT_NAMES: dict[CheckKind, tuple[str, ...]] = {
    CheckKind.LINT: ("lint",),
    CheckKind.TYPES: ("check:types", "typecheck", "types"),
    CheckKind.TESTS: ("test",),
}


def find_script_runner(checkout_directory: Path) -> str | None:
    """Find how the repository runs package scripts, from its lockfile."""
    for lockfile_name, runner in SCRIPT_RUNNERS:
        if (checkout_directory / lockfile_name).is_file():
            return runner

    return None


def list_script_names(checkout_directory: Path) -> frozenset[str]:
    """List the scripts of the root package.json."""
    text = read_regular_text_file(checkout_directory, PACKAGE_MANIFEST_NAME)

    if text is None:
        return frozenset()

    return frozenset(parse_package_manifest(text).scripts)


def detect_check_commands(checkout_directory: Path) -> dict[CheckKind, str]:
    """Find the repository's own command for each check it has."""
    runner = find_script_runner(checkout_directory)
    available_names = list_script_names(checkout_directory)

    if runner is None:
        return {}

    commands: dict[CheckKind, str] = {}

    for check_kind, names in SCRIPT_NAMES.items():
        matching_names = [name for name in names if name in available_names]

        if matching_names:
            commands[check_kind] = f"{runner} {matching_names[0]}"

    return commands
