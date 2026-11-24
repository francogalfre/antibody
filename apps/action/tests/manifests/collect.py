from pathlib import Path

from antibody.action.manifests.collect import collect_dependency_names
from antibody.action.manifests.limits import MAXIMUM_MANIFESTS_READ

POM = """<project><dependencies>
<dependency>
  <groupId>org.slf4j</groupId>
  <artifactId>slf4j-api</artifactId>
</dependency></dependencies></project>"""
GRADLE = "dependencies {\n    implementation 'com.google.guava:guava:33.0.0'\n}\n"
GO_MOD = (
    "module acme\n\nrequire (\n\tgithub.com/spf13/cobra v1.8.0\n)\n"
    "require golang.org/x/text v0.14.0\n"
)
CARGO = '[dependencies]\nserde = "1"\n[dev-dependencies]\ntokio = { version = "1" }\n'
CSPROJ = (
    '<Project><ItemGroup><PackageReference Include="Newtonsoft.Json" Version="13" />'
    "</ItemGroup></Project>"
)


def write(directory: Path, relative_path: str, text: str) -> None:
    path = directory / relative_path
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)


def test_every_ecosystem_manifest_adds_its_names(tmp_path: Path) -> None:
    write(
        tmp_path,
        "package.json",
        '{"dependencies": {"react": "19"}, "devDependencies": {"vitest": "3"}}',
    )
    write(tmp_path, "pyproject.toml", '[project]\ndependencies = ["Pydantic_Core>=2"]\n')
    write(tmp_path, "docs/requirements.txt", "# tools\n-r base.txt\nhttpx==0.28\n")
    write(tmp_path, "go.mod", GO_MOD)
    write(tmp_path, "Cargo.toml", CARGO)
    write(tmp_path, "pom.xml", POM)
    write(tmp_path, "build.gradle", GRADLE)
    write(tmp_path, "Gemfile", "source 'https://rubygems.org'\ngem 'rails', '~> 7'\n")
    write(tmp_path, "composer.json", '{"require": {"php": ">=8", "laravel/framework": "11"}}')
    write(tmp_path, "app/App.csproj", CSPROJ)

    names = collect_dependency_names(tmp_path)

    assert {"react", "vitest", "pydantic-core", "httpx", "rails", "laravel/framework"} <= names
    assert {"github.com/spf13/cobra", "golang.org/x/text", "serde", "tokio"} <= names
    assert {"org.slf4j:slf4j-api", "slf4j-api", "com.google.guava:guava", "guava"} <= names
    assert "Newtonsoft.Json" in names
    assert "php" not in names


def test_invalid_manifests_and_vendored_folders_add_nothing(tmp_path: Path) -> None:
    write(tmp_path, "package.json", "not json")
    write(tmp_path, "Cargo.toml", "= broken")
    write(tmp_path, "composer.json", "[]")
    write(tmp_path, "node_modules/left/package.json", '{"dependencies": {"left-pad": "1"}}')

    assert collect_dependency_names(tmp_path) == frozenset()


def test_a_symlinked_manifest_is_never_read(tmp_path: Path) -> None:
    outside = tmp_path / "outside"
    outside.mkdir()
    write(outside, "package.json", '{"dependencies": {"secret": "1"}}')
    checkout = tmp_path / "checkout"
    checkout.mkdir()
    (checkout / "package.json").symlink_to(outside / "package.json")

    assert collect_dependency_names(checkout) == frozenset()


def test_the_number_of_manifests_read_is_bounded(tmp_path: Path) -> None:
    for index in range(MAXIMUM_MANIFESTS_READ + 20):
        write(tmp_path, f"p{index:04d}/package.json", f'{{"dependencies": {{"dep{index}": "1"}}}}')

    names = collect_dependency_names(tmp_path)

    assert len(names) == MAXIMUM_MANIFESTS_READ
    assert "dep0" in names
    assert f"dep{MAXIMUM_MANIFESTS_READ + 10}" not in names
