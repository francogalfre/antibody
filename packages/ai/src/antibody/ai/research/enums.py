from enum import StrEnum


class Ecosystem(StrEnum):
    NPM = "npm"
    PYPI = "pypi"
    CRATES = "crates"
    GO = "go"
    MAVEN = "maven"
    RUBYGEMS = "rubygems"
    PACKAGIST = "packagist"
    NUGET = "nuget"
