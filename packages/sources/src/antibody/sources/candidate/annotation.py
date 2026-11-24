from antibody.contracts.finding.enums import FindingOrigin
from antibody.github.collect.schema import (
    CheckAnnotation,
    CheckRun,
    PullRequestFailedChecks,
)
from antibody.sources.candidate.limits import LOG_EXCERPT_MAXIMUM_LENGTH_IN_CHARACTERS
from antibody.sources.candidate.schema import Candidate
from antibody.sources.ci.noise import is_environment_noise, should_keep_annotation

CHECK_ASSOCIATION = "NONE"


def build_log_excerpt(check_run: CheckRun) -> str:
    """Take the start of the check run output as a log excerpt.

    Args:
        check_run: A failed check run.

    Returns:
        The excerpt, empty when the check run has no output text.
    """
    return (check_run.text or "")[:LOG_EXCERPT_MAXIMUM_LENGTH_IN_CHARACTERS]


def build_annotation_body(annotation: CheckAnnotation, check_run: CheckRun) -> str:
    """Join an annotation message with the log excerpt of its check run.

    Args:
        annotation: One annotation of the check run.
        check_run: The failed check run.

    Returns:
        The text that describes the failure.
    """
    title = f"{annotation.title}: " if annotation.title else ""
    excerpt = build_log_excerpt(check_run)
    suffix = f"\n\n{excerpt}" if excerpt else ""

    return f"{title}{annotation.message}{suffix}"


def describe_summary(check_run: CheckRun) -> tuple[tuple[str, str | None, int | None], ...]:
    """Describe a check run from its summary when no annotation is usable.

    Args:
        check_run: A failed check run.

    Returns:
        One entry from the summary or log excerpt, or none when it is environment noise.
    """
    summary = check_run.summary or build_log_excerpt(check_run)

    if not summary or is_environment_noise(summary, None):
        return ()

    return ((summary, None, None),)


def list_failure_descriptions(
    check_run: CheckRun,
) -> tuple[tuple[str, str | None, int | None], ...]:
    """List the body, path and line of every failure in a check run.

    Args:
        check_run: A failed check run.

    Returns:
        One entry per kept annotation, or a single entry from the summary when none is
        usable. Environment noise is dropped.
    """
    annotations = tuple(
        annotation
        for annotation in check_run.annotations.nodes
        if should_keep_annotation(annotation, check_run)
    )

    if not annotations:
        return describe_summary(check_run)

    return tuple(
        (
            build_annotation_body(annotation, check_run),
            annotation.path,
            annotation.location.start.line if annotation.location else None,
        )
        for annotation in annotations
    )


def build_annotation_candidates(
    pull_request: PullRequestFailedChecks, check_run: CheckRun
) -> tuple[Candidate, ...]:
    """Turn the annotations of one failed check run into candidates.

    Args:
        pull_request: The pull request the check run belongs to.
        check_run: A failed check run with a completion time.

    Returns:
        One candidate per annotation, or one from the summary when there are none.
    """
    if check_run.completed_at is None:
        return ()

    url = check_run.details_url or pull_request.url
    bodies_with_locations = list_failure_descriptions(check_run)

    return tuple(
        Candidate(
            id=f"{check_run.id}:{index}",
            origin=FindingOrigin.CHECK_ANNOTATION,
            pull_request_number=pull_request.number,
            author_login=check_run.name,
            is_bot_author=True,
            author_association=CHECK_ASSOCIATION,
            body=body,
            path=path,
            line=line,
            url=url,
            created_at=check_run.completed_at,
        )
        for index, (body, path, line) in enumerate(bodies_with_locations)
    )


def build_failed_check_candidates(
    pull_requests: tuple[PullRequestFailedChecks, ...],
) -> tuple[Candidate, ...]:
    """Turn collected failed check runs into candidates.

    Args:
        pull_requests: Pull requests with their failed check runs.

    Returns:
        One candidate per annotation of every failed check run.
    """
    return tuple(
        candidate
        for pull_request in pull_requests
        for check_run in pull_request.check_runs
        for candidate in build_annotation_candidates(pull_request, check_run)
    )
