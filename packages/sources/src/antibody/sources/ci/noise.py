from antibody.github.collect.schema import CheckAnnotation, CheckRun
from antibody.sources.ci.patterns import (
    ANALYSIS_CHECK_NAME_PATTERN,
    ENVIRONMENT_DEPRECATION_PATTERNS,
    WORKFLOW_FOLDER_PREFIX,
)

FAILURE_ANNOTATION_LEVEL = "FAILURE"


def is_workflow_path(path: str) -> bool:
    """Tell whether a path is the workflow folder or inside it.

    Args:
        path: A repository-relative path.

    Returns:
        True for the workflow folder and anything below it.
    """
    return path == WORKFLOW_FOLDER_PREFIX or path.startswith(f"{WORKFLOW_FOLDER_PREFIX}/")


def is_environment_noise(text: str, path: str | None) -> bool:
    """Tell whether an annotation is runner or actions deprecation noise.

    Args:
        text: The annotation title and message.
        path: The annotated path, or None when there is none.

    Returns:
        True when the text matches a known deprecation pattern and the annotation points at
        no file or at a workflow file.
    """
    if path is not None and not is_workflow_path(path):
        return False

    return any(pattern.search(text) for pattern in ENVIRONMENT_DEPRECATION_PATTERNS)


def should_keep_annotation(annotation: CheckAnnotation, check_run: CheckRun) -> bool:
    """Tell whether an annotation can describe a coding agent mistake.

    Args:
        annotation: One annotation of the check run.
        check_run: The failed check run.

    Returns:
        True for failure annotations, and for warnings or notices only when the check is a
        lint, type or test check. Deprecation noise never passes.
    """
    is_failure = annotation.annotation_level == FAILURE_ANNOTATION_LEVEL
    is_analysis_check = ANALYSIS_CHECK_NAME_PATTERN.search(check_run.name) is not None

    if not is_failure and not is_analysis_check:
        return False

    text = f"{annotation.title or ''} {annotation.message}"

    return not is_environment_noise(text, annotation.path)
