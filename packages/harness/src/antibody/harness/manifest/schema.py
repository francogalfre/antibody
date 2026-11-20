from pydantic import BaseModel, ConfigDict, Field, JsonValue


class ManifestModel(BaseModel):
    model_config = ConfigDict(frozen=True, extra="ignore", populate_by_name=True)


class PackageManifest(ManifestModel):
    dependencies: dict[str, JsonValue] = {}
    development_dependencies: dict[str, JsonValue] = Field(default={}, alias="devDependencies")
    scripts: dict[str, JsonValue] = {}


class DependencyGroupInclude(ManifestModel):
    include_group: str = Field(alias="include-group")


class ProjectTable(ManifestModel):
    dependencies: list[str] = []
    optional_dependencies: dict[str, list[str]] = Field(default={}, alias="optional-dependencies")


class PyrightTable(ManifestModel):
    type_checking_mode: str | None = Field(default=None, alias="typeCheckingMode")


class MypyTable(ManifestModel):
    is_strict: bool = Field(default=False, alias="strict")


class ToolTables(ManifestModel):
    ruff: dict[str, JsonValue] | None = None
    pytest: dict[str, JsonValue] | None = None
    pyright: PyrightTable | None = None
    mypy: MypyTable | None = None
    import_linter: dict[str, JsonValue] | None = Field(default=None, alias="importlinter")


class PyprojectManifest(ManifestModel):
    project: ProjectTable = ProjectTable()
    dependency_groups: dict[str, list[str | DependencyGroupInclude]] = Field(
        default={}, alias="dependency-groups"
    )
    tool: ToolTables = ToolTables()


class CompilerOptions(ManifestModel):
    is_strict: bool = Field(default=False, alias="strict")


class TypescriptConfiguration(ManifestModel):
    compiler_options: CompilerOptions = Field(default=CompilerOptions(), alias="compilerOptions")
