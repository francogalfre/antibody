import sys

import structlog


def route_logs_to_standard_error() -> None:
    """Send structlog events to stderr so progress shows while the report goes to stdout."""
    structlog.configure(logger_factory=structlog.PrintLoggerFactory(file=sys.stderr))
