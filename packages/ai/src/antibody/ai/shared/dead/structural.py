import posixpath

from pydantic import ValidationError

from antibody.ai.engineer.schema import RepositoryReader
from antibody.ai.shared.dead.messages import DEAD_RULE_DIRECTORY_REASON, ZERO_RULES_REASON
from antibody.ai.shared.dead.patterns import (
    AST_GREP_CONFIGURATION_NAMES,
    SEMGREP_CONFIGURATION_NAMES,
)
from antibody.ai.shared.dead.rules import list_rule_files
from antibody.ai.shared.dead.schema import AstGrepConfiguration, SemgrepConfiguration
from antibody.ai.shared.syntax.yamlsyntax import build_yaml_loader
from antibody.contracts.patch.schema import Patch, PatchFile


def parse_yaml_document(text: str) -> object | None:
    """Read the first YAML document of a text, or nothing when it does not parse."""
    documents = list(build_yaml_loader().load_all(text))

    return documents[0] if documents else None


def find_ast_grep_problem(reader: RepositoryReader, patch: Patch, file: PatchFile) -> str | None:
    """Explain why an ast-grep configuration has no rules to run, if it has none."""
    try:
        configuration = AstGrepConfiguration.model_validate(parse_yaml_document(file.content or ""))

    except ValidationError:
        return None

    if not configuration.rule_directories:
        return ZERO_RULES_REASON.format(path=file.path)

    base_directory = posixpath.dirname(file.path)

    for directory in configuration.rule_directories:
        resolved = posixpath.normpath(posixpath.join(base_directory, directory))

        if not list_rule_files(reader, patch, resolved):
            return DEAD_RULE_DIRECTORY_REASON.format(path=file.path, directory=resolved)

    return None


def find_semgrep_problem(file: PatchFile) -> str | None:
    """Explain why a Semgrep configuration has no rules, if it has none."""
    try:
        configuration = SemgrepConfiguration.model_validate(parse_yaml_document(file.content or ""))

    except ValidationError:
        return None

    return None if configuration.rules else ZERO_RULES_REASON.format(path=file.path)


def find_structural_problem(reader: RepositoryReader, patch: Patch, file: PatchFile) -> str | None:
    """Check a rule engine configuration of the patch for dead or empty rules.

    Args:
        reader: The repository reader of the run.
        patch: The patch the file belongs to.
        file: One written file of the patch.

    Returns:
        A fixed sentence when the file is an ast-grep or Semgrep configuration with no rules,
        otherwise None.
    """
    name = posixpath.basename(file.path)

    if name in AST_GREP_CONFIGURATION_NAMES:
        return find_ast_grep_problem(reader, patch, file)

    if name in SEMGREP_CONFIGURATION_NAMES:
        return find_semgrep_problem(file)

    return None
