from pydantic import Field

from antibody.contracts.base.model import ContractModel
from antibody.contracts.language.enums import Language
from antibody.contracts.tool.enums import ToolCategory, ToolName


class LanguageMarker(ContractModel):
    language: Language
    pattern: str


class ManifestHint(ContractModel):
    manifest_pattern: str
    text_pattern: str


class TextSignal(ContractModel):
    path_pattern: str
    text_pattern: str


class ToolSpec(ContractModel):
    tool: ToolName
    category: ToolCategory
    marker_patterns: tuple[str, ...] = ()
    manifest_hints: tuple[ManifestHint, ...] = ()


class LanguagePack(ContractModel):
    languages: tuple[Language, ...] = ()
    is_primary: bool = True
    markers: tuple[LanguageMarker, ...] = ()
    extensions: dict[str, Language] = Field(default_factory=dict)
    tools: tuple[ToolSpec, ...] = ()
    built_in_categories: frozenset[ToolCategory] = frozenset()
    strict_languages: frozenset[Language] = frozenset()
    strictness_signals: tuple[TextSignal, ...] = ()
    boundary_signals: tuple[TextSignal, ...] = ()
