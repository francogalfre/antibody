import logging

from antibody.github.transport.silence import LIBRARY_LOGGER_NAME, silence_library_logging


def test_library_logger_is_silenced_below_critical() -> None:
    silence_library_logging()

    assert not logging.getLogger(LIBRARY_LOGGER_NAME).isEnabledFor(logging.ERROR)
