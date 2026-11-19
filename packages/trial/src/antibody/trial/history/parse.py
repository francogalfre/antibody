from antibody.trial.history.limits import COMMIT_SEPARATOR, FILES_PER_COMMIT_MAX_COUNT


def parse_commit_file_sets(log_output: str) -> tuple[frozenset[str], ...]:
    """Split git log output into the set of files each commit touched.

    Args:
        log_output: Output of git log with a record separator before each commit.

    Returns:
        One file set per commit, skipping empty and oversized commits.
    """
    commit_blocks = log_output.split(COMMIT_SEPARATOR)
    file_sets = (
        frozenset(line.strip() for line in block.splitlines() if line.strip())
        for block in commit_blocks
    )

    return tuple(files for files in file_sets if 0 < len(files) <= FILES_PER_COMMIT_MAX_COUNT)
