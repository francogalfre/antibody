from pydantic import BaseModel, ConfigDict, Field, JsonValue


class ManifestTable(BaseModel):
    model_config = ConfigDict(frozen=True, extra="ignore", populate_by_name=True)


class CargoWorkspace(ManifestTable):
    dependencies: dict[str, JsonValue] = {}


class CargoManifest(ManifestTable):
    dependencies: dict[str, JsonValue] = {}
    development_dependencies: dict[str, JsonValue] = Field(default={}, alias="dev-dependencies")
    build_dependencies: dict[str, JsonValue] = Field(default={}, alias="build-dependencies")
    workspace: CargoWorkspace = CargoWorkspace()


class ComposerManifest(ManifestTable):
    require: dict[str, JsonValue] = {}
    development_require: dict[str, JsonValue] = Field(default={}, alias="require-dev")
