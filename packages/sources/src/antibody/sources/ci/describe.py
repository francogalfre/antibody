from antibody.github.collect.schema import CheckAnnotation, CheckRun
from antibody.sources.ci.lines import extract_error_lines
from antibody.sources.ci.patterns import (
    FAILED_STEP_CONCLUSION,
    GENERIC_EXIT_CODE_PATTERN,
    POST_STEP_PREFIXES,
)


def is_generic_exit_code(annotation: CheckAnnotation) -> bool:
    """Tell whether an annotation only says that a step exited with a code.

    Args:
        annotation: One annotation of a failed check run.

    Returns:
        True when the message is the generic exit code sentence and nothing more.
    """
    return GENERIC_EXIT_CODE_PATTERN.match(annotation.message) is not None


def find_failed_step_name(check_run: CheckRun) -> str | None:
    """Find the first step of a job that failed.

    Args:
        check_run: A failed check run with its steps.

    Returns:
        The name of the failed step, or None when no step is marked failed.
    """
    for step in check_run.steps.nodes:
        if step.conclusion == FAILED_STEP_CONCLUSION and not step.name.startswith(
            POST_STEP_PREFIXES
        ):
            return step.name

    return None


def build_failure_context(check_run: CheckRun) -> str:
    """Name the workflow, the job and the failed step of a check run.

    Args:
        check_run: A failed check run.

    Returns:
        One line such as `Workflow: ci, job: lint, failed step: Run oxlint`.
    """
    parts: list[str] = []

    if check_run.workflow_name:
        parts.append(f"Workflow: {check_run.workflow_name}")

    parts.append(f"job: {check_run.name}" if parts else f"Job: {check_run.name}")

    step_name = find_failed_step_name(check_run)

    if step_name:
        parts.append(f"failed step: {step_name}")

    return ", ".join(parts)


def describe_annotation(annotation: CheckAnnotation, check_run: CheckRun) -> str | None:
    """Describe one annotation with the context a reader needs to act on it.

    Args:
        annotation: One annotation of the failed check run.
        check_run: The failed check run.

    Returns:
        The annotation text first, then the workflow, job and step, then the first error
        lines of the job output. None when the annotation is only the generic exit code and
        nothing names the failed step or the error.
    """
    error_lines = extract_error_lines(
        "\n".join(filter(None, (annotation.raw_details, check_run.text, check_run.summary)))
    )
    step_name = find_failed_step_name(check_run)

    if is_generic_exit_code(annotation) and not error_lines and step_name is None:
        return None

    title = f"{annotation.title}: " if annotation.title else ""
    sections = [f"{title}{annotation.message}", build_failure_context(check_run), *error_lines]

    return "\n".join(sections)
