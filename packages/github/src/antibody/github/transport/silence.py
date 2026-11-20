import logging

LIBRARY_LOGGER_NAME = "githubkit"


def silence_library_logging() -> None:
    """Stop githubkit from logging its own errors and tracebacks."""
    logging.getLogger(LIBRARY_LOGGER_NAME).setLevel(logging.CRITICAL)
