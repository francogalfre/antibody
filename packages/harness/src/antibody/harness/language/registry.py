import re

from antibody.contracts.language.enums import Language
from antibody.contracts.tool.enums import ToolCategory, ToolName
from antibody.harness.language.packs import (
    assistants,
    automation,
    csharp,
    dart,
    docker,
    elixir,
    go,
    javascript,
    jvm,
    multi,
    php,
    python,
    ruby,
    rust,
    shell,
    sql,
    swift,
    terraform,
)
from antibody.harness.language.schema import LanguagePack, ToolSpec

PACKS: tuple[LanguagePack, ...] = (
    assistants.PACK,
    automation.PACK,
    javascript.PACK,
    python.PACK,
    go.PACK,
    rust.PACK,
    jvm.PACK,
    ruby.PACK,
    php.PACK,
    csharp.PACK,
    swift.PACK,
    dart.PACK,
    elixir.PACK,
    shell.PACK,
    terraform.PACK,
    sql.PACK,
    docker.PACK,
    multi.PACK,
)

TOOL_SPECS: tuple[ToolSpec, ...] = tuple(spec for pack in PACKS for spec in pack.tools)

CATEGORY_BY_TOOL: dict[ToolName, ToolCategory] = {spec.tool: spec.category for spec in TOOL_SPECS}

PACK_BY_TOOL: dict[ToolName, LanguagePack] = {
    spec.tool: pack for pack in PACKS for spec in pack.tools
}

PRIMARY_LANGUAGES: frozenset[Language] = frozenset(
    language for pack in PACKS if pack.is_primary for language in pack.languages
)

STRICT_LANGUAGES: frozenset[Language] = frozenset(
    language for pack in PACKS for language in pack.strict_languages
)

COMPILED_MARKER_PATTERNS: tuple[tuple[ToolName, re.Pattern[str]], ...] = tuple(
    (spec.tool, re.compile(pattern)) for spec in TOOL_SPECS for pattern in spec.marker_patterns
)

COMPILED_MANIFEST_HINTS: tuple[tuple[ToolName, re.Pattern[str], re.Pattern[str]], ...] = tuple(
    (spec.tool, re.compile(hint.manifest_pattern), re.compile(hint.text_pattern))
    for spec in TOOL_SPECS
    for hint in spec.manifest_hints
)

COMPILED_LANGUAGE_MARKERS: tuple[tuple[Language, re.Pattern[str]], ...] = tuple(
    (marker.language, re.compile(marker.pattern)) for pack in PACKS for marker in pack.markers
)

LANGUAGE_BY_EXTENSION: dict[str, Language] = {
    extension: language for pack in PACKS for extension, language in pack.extensions.items()
}
