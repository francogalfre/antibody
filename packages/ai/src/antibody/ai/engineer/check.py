from pydantic_ai import RunContext

from antibody.ai.engineer.enums import CheckKind
from antibody.ai.engineer.schema import CheckOutcome, EngineerDependencies


def run_check(run_context: RunContext[EngineerDependencies], check_kind: CheckKind) -> CheckOutcome:
    """Ask for the repository linter, type checker or tests to run on the staged files.

    Checks may be refused in this job. You never run commands yourself and you never
    claim a check passed when the reply carries a refusal.

    Args:
        run_context: Run context holding the injected dependencies.
        check_kind: Which check to run: lint, types or tests.

    Returns:
        The check result, or the reason no check was run.
    """
    dependencies = run_context.deps
    outcome = dependencies.check_runner.run_check(check_kind)

    if outcome.result is not None:
        dependencies.staged.check_results.append(outcome.result)

    return outcome
