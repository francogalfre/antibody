from antibody.ai.shared.syntax.enums import SyntaxFormat
from antibody.ai.shared.syntax.formats import detect_syntax_format
from antibody.ai.shared.syntax.frontmatter import is_frontmatter_valid
from antibody.ai.shared.syntax.jsonsyntax import is_valid_json
from antibody.ai.shared.syntax.messages import INVALID_SYNTAX_REASON
from antibody.ai.shared.syntax.tomlsyntax import is_valid_toml
from antibody.ai.shared.syntax.yamlsyntax import is_valid_yaml
from antibody.contracts.patch.schema import Patch, PatchFile

VALIDATORS = {
    SyntaxFormat.YAML: is_valid_yaml,
    SyntaxFormat.JSON: is_valid_json,
    SyntaxFormat.TOML: is_valid_toml,
    SyntaxFormat.FRONTMATTER: is_frontmatter_valid,
}


def describe_syntax_problem(file: PatchFile) -> str | None:
    """Parse one staged file according to its name.

    Args:
        file: The staged file change.

    Returns:
        A fixed sentence when the file does not parse, otherwise None.
    """
    syntax_format = detect_syntax_format(file.path)

    if syntax_format is None or file.content is None:
        return None

    if VALIDATORS[syntax_format](file.content):
        return None

    return INVALID_SYNTAX_REASON.format(path=file.path, format=syntax_format.value)


def find_syntax_problems(patch: Patch) -> tuple[str, ...]:
    """List a fixed sentence for every staged file that does not parse.

    Args:
        patch: The patch to check. No repository code is run.

    Returns:
        One sentence per broken file, naming the path and the format and never the content.
    """
    problems = (describe_syntax_problem(file) for file in patch.files)

    return tuple(problem for problem in problems if problem is not None)
