from pydantic import BaseModel, ConfigDict, Field


class AstGrepConfiguration(BaseModel):
    model_config = ConfigDict(frozen=True, extra="ignore", populate_by_name=True)

    rule_directories: tuple[str, ...] = Field(default=(), alias="ruleDirs")


class SemgrepConfiguration(BaseModel):
    model_config = ConfigDict(frozen=True, extra="ignore")

    rules: tuple[object, ...] = ()
