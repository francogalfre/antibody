from antibody.contracts.language.enums import Language
from antibody.contracts.tool.enums import ToolCategory, ToolName
from antibody.harness.allowlist import locations
from antibody.harness.language.schema import (
    LanguageMarker,
    LanguagePack,
    ManifestHint,
    ToolSpec,
)

PYPROJECT = locations.ANYWHERE + r"pyproject\.toml"


def _pyproject_hint(text_pattern: str) -> ManifestHint:
    return ManifestHint(manifest_pattern=PYPROJECT, text_pattern=text_pattern)


PACK = LanguagePack(
    languages=(Language.PYTHON,),
    markers=(
        LanguageMarker(language=Language.PYTHON, pattern=PYPROJECT),
        LanguageMarker(language=Language.PYTHON, pattern=locations.ANYWHERE + r"setup\.(?:py|cfg)"),
        LanguageMarker(
            language=Language.PYTHON, pattern=locations.ANYWHERE + r"requirements[^/]*\.txt"
        ),
        LanguageMarker(language=Language.PYTHON, pattern=locations.ANYWHERE + r"Pipfile"),
    ),
    extensions={"py": Language.PYTHON, "pyi": Language.PYTHON},
    tools=(
        ToolSpec(
            tool=ToolName.RUFF,
            category=ToolCategory.LINTER,
            marker_patterns=(locations.RUFF_FILE,),
        ),
        ToolSpec(
            tool=ToolName.PYRIGHT,
            category=ToolCategory.TYPE_CHECKER,
            marker_patterns=(locations.ANYWHERE + r"pyrightconfig\.json",),
        ),
        ToolSpec(
            tool=ToolName.MYPY,
            category=ToolCategory.TYPE_CHECKER,
            marker_patterns=(locations.ANYWHERE + r"\.?mypy\.ini",),
        ),
        ToolSpec(
            tool=ToolName.PYTEST,
            category=ToolCategory.TEST_RUNNER,
            marker_patterns=(locations.ANYWHERE + r"pytest\.ini",),
        ),
        ToolSpec(
            tool=ToolName.BLACK,
            category=ToolCategory.FORMATTER,
            manifest_hints=(_pyproject_hint(r"(?m)^\[tool\.black\]"),),
        ),
        ToolSpec(
            tool=ToolName.ISORT,
            category=ToolCategory.FORMATTER,
            marker_patterns=(locations.ANYWHERE + r"\.isort\.cfg",),
            manifest_hints=(_pyproject_hint(r"(?m)^\[tool\.isort\]"),),
        ),
        ToolSpec(
            tool=ToolName.IMPORT_LINTER,
            category=ToolCategory.BOUNDARY_CHECKER,
            marker_patterns=(locations.IMPORT_LINTER_FILE,),
            manifest_hints=(_pyproject_hint(r"(?m)^\[tool\.importlinter\]"),),
        ),
    ),
    strict_languages=frozenset({Language.PYTHON}),
)
