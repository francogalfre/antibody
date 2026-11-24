from collections.abc import Callable
from pathlib import Path

import pytest

from antibody.contracts.language.enums import Language
from antibody.harness.language.detect import detect_languages, detect_languages_from_paths

WriteRepository = Callable[[dict[str, str]], Path]

MARKER_CASES = [
    ("go.mod", Language.GO),
    ("services/api/go.mod", Language.GO),
    ("Cargo.toml", Language.RUST),
    ("pom.xml", Language.JAVA),
    ("build.gradle", Language.JAVA),
    ("build.gradle.kts", Language.KOTLIN),
    ("Gemfile", Language.RUBY),
    ("composer.json", Language.PHP),
    ("src/App/App.csproj", Language.CSHARP),
    ("global.json", Language.CSHARP),
    ("Package.swift", Language.SWIFT),
    ("pubspec.yaml", Language.DART),
    ("mix.exs", Language.ELIXIR),
    ("package.json", Language.JAVASCRIPT),
    ("tsconfig.json", Language.TYPESCRIPT),
    ("pyproject.toml", Language.PYTHON),
    ("requirements.txt", Language.PYTHON),
]

EXTENSION_CASES = [
    ("go", Language.GO),
    ("rs", Language.RUST),
    ("java", Language.JAVA),
    ("kt", Language.KOTLIN),
    ("rb", Language.RUBY),
    ("php", Language.PHP),
    ("cs", Language.CSHARP),
    ("swift", Language.SWIFT),
    ("dart", Language.DART),
    ("ex", Language.ELIXIR),
    ("sh", Language.SHELL),
    ("tf", Language.TERRAFORM),
    ("sql", Language.SQL),
    ("tsx", Language.TYPESCRIPT),
    ("py", Language.PYTHON),
]


@pytest.mark.parametrize(("path", "language"), MARKER_CASES)
def test_a_manifest_marker_detects_its_language(path: str, language: Language) -> None:
    assert language in detect_languages_from_paths([path])


@pytest.mark.parametrize(("extension", "language"), EXTENSION_CASES)
def test_several_files_with_an_extension_detect_the_language(
    extension: str, language: Language
) -> None:
    paths = [f"src/file{number}.{extension}" for number in range(3)]

    assert detect_languages_from_paths(paths) == {language}


@pytest.mark.parametrize(("extension", "language"), EXTENSION_CASES)
def test_one_stray_file_does_not_make_a_language(extension: str, language: Language) -> None:
    assert language not in detect_languages_from_paths([f"scripts/one.{extension}"])


def test_a_bare_repository_has_no_languages(bare_repository: Path) -> None:
    assert detect_languages(bare_repository) == frozenset()


def test_a_polyglot_checkout_reports_every_language(write_repository: WriteRepository) -> None:
    root = write_repository(
        {
            "go.mod": "module x\n",
            "web/package.json": "{}",
            "web/tsconfig.json": "{}",
            "Cargo.toml": "[package]\n",
        }
    )

    assert detect_languages(root) == {
        Language.GO,
        Language.JAVASCRIPT,
        Language.TYPESCRIPT,
        Language.RUST,
    }


def test_vendored_folders_are_not_sampled(write_repository: WriteRepository) -> None:
    root = write_repository({"vendor/go.mod": "module x\n", "node_modules/a/package.json": "{}"})

    assert detect_languages(root) == frozenset()


def test_sampling_is_bounded() -> None:
    paths = [f"src/a{number}.rb" for number in range(30_000)]

    assert detect_languages_from_paths(iter(paths)) == {Language.RUBY}
