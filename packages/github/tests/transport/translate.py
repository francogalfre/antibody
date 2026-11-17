from antibody.github.transport.translate import is_status_code_transient


def test_server_errors_are_transient() -> None:
    assert is_status_code_transient(502)


def test_too_many_requests_is_transient() -> None:
    assert is_status_code_transient(429)


def test_not_found_is_permanent() -> None:
    assert not is_status_code_transient(404)
