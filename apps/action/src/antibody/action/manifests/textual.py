from antibody.action.manifests.patterns import (
    COMMENT_PREFIXES,
    GEM_PATTERN,
    GO_REQUIRE_PATTERN,
    GRADLE_COORDINATE_PATTERN,
    MAVEN_DEPENDENCY_PATTERN,
    PACKAGE_REFERENCE_PATTERN,
    REQUIREMENT_LINE_PATTERN,
)


def read_requirements_names(text: str) -> frozenset[str]:
    """Read the package names of a requirements.txt.

    Args:
        text: Content of the file.

    Returns:
        Lowercase names with underscores as hyphens. Options and comments are skipped.
    """
    lines = (line.strip() for line in text.splitlines())
    names = (
        match.group(1)
        for line in lines
        if line and not line.startswith(COMMENT_PREFIXES)
        if (match := REQUIREMENT_LINE_PATTERN.match(line)) is not None
    )

    return frozenset(name.lower().replace("_", "-") for name in names)


def read_go_module_names(text: str) -> frozenset[str]:
    """Read the module paths a go.mod requires.

    Args:
        text: Content of the file.

    Returns:
        The module paths as written.
    """
    return frozenset(GO_REQUIRE_PATTERN.findall(text))


def read_maven_names(text: str) -> frozenset[str]:
    """Read the dependencies of a pom.xml, best effort.

    Args:
        text: Content of the file.

    Returns:
        Each dependency as group:artifact and as the artifact alone.
    """
    pairs = MAVEN_DEPENDENCY_PATTERN.findall(text)

    return frozenset(f"{group}:{artifact}" for group, artifact in pairs) | frozenset(
        artifact for _, artifact in pairs
    )


def read_gradle_names(text: str) -> frozenset[str]:
    """Read the coordinates of a Gradle build file, best effort.

    Args:
        text: Content of the file.

    Returns:
        Each dependency as group:artifact and as the artifact alone.
    """
    pairs = GRADLE_COORDINATE_PATTERN.findall(text)

    return frozenset(f"{group}:{artifact}" for group, artifact in pairs) | frozenset(
        artifact for _, artifact in pairs
    )


def read_gem_names(text: str) -> frozenset[str]:
    """Read the gems of a Gemfile.

    Args:
        text: Content of the file.

    Returns:
        The gem names as written.
    """
    return frozenset(GEM_PATTERN.findall(text))


def read_package_reference_names(text: str) -> frozenset[str]:
    """Read the package references of a .NET project file.

    Args:
        text: Content of the file.

    Returns:
        The package names as written.
    """
    return frozenset(PACKAGE_REFERENCE_PATTERN.findall(text))
