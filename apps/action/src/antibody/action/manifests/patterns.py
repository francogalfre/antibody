import re

REQUIREMENT_LINE_PATTERN = re.compile(r"^([A-Za-z0-9][A-Za-z0-9._-]*)", re.MULTILINE)
GO_REQUIRE_PATTERN = re.compile(r"^\s*(?:require\s+)?([\w.~-]+\.\w+/[^\s]+)\s+v\d", re.MULTILINE)
MAVEN_DEPENDENCY_PATTERN = re.compile(
    r"<dependency>\s*<groupId>\s*([^<\s]+)\s*</groupId>\s*<artifactId>\s*([^<\s]+)\s*</artifactId>"
)
GRADLE_COORDINATE_PATTERN = re.compile(r"""['"]([\w.\-]+):([\w.\-]+):[^'"\s]+['"]""")
GEM_PATTERN = re.compile(r"""^\s*gem\s+['"]([^'"]+)['"]""", re.MULTILINE)
PACKAGE_REFERENCE_PATTERN = re.compile(r"""<PackageReference\s+Include=["']([^"']+)["']""")
COMMENT_PREFIXES = ("#", "-")
