from pydantic_ai import RunContext

from antibody.agent.tools.enums import CheckKind
from antibody.agent.tools.schema import EngineerDependencies
from antibody.contracts.patch.schema import CheckResult


def run_check(run_context: RunContext[EngineerDependencies], check_kind: CheckKind) -> CheckResult:
    """Run the repository linter, type checker or tests on the staged files.

    The pipeline runs the check in a sandbox. You never run commands yourself.

    Args:
        run_context: Run context holding the injected dependencies.
        check_kind: Which check to run: lint, types or tests.

    Returns:
        The command, whether it passed and an excerpt of its output.
    """
    dependencies = run_context.deps
    staged_files = tuple(dependencies.staged.files.values())

    result = dependencies.check_runner.run_check(check_kind, staged_files)
    dependencies.staged.check_results.append(result)

    return result
