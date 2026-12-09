from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

from antibody.action.environment.schema import StepEnvironment
from antibody.action.oidc.limits import (
    JSON_CONTENT_TYPE,
    MODEL_KEY_PATH,
    OIDC_AUDIENCE,
    RUN_GATE_PATH,
    RUN_REPORT_PATH,
)
from antibody.action.oidc.schema import HttpRequest


def build_token_request(environment: StepEnvironment) -> HttpRequest:
    """Build the request that asks GitHub for an OIDC token with the Antibody audience."""
    parts = urlsplit(environment.oidc_request_url)
    query = [*parse_qsl(parts.query), ("audience", OIDC_AUDIENCE)]
    url = urlunsplit(parts._replace(query=urlencode(query)))
    bearer = environment.oidc_request_token.get_secret_value()

    return HttpRequest(method="GET", url=url, headers={"Authorization": f"Bearer {bearer}"})


def build_authorized_headers(oidc_token: str) -> dict[str, str]:
    """Build the headers that identify this workflow to the Antibody API."""
    return {"Authorization": f"Bearer {oidc_token}", "Content-Type": JSON_CONTENT_TYPE}


def build_model_key_request(api_url: str, oidc_token: str) -> HttpRequest:
    """Build the request that fetches the stored model key."""
    return HttpRequest(
        method="POST",
        url=api_url.rstrip("/") + MODEL_KEY_PATH,
        headers=build_authorized_headers(oidc_token),
        body="{}",
    )


def build_run_gate_request(api_url: str, oidc_token: str) -> HttpRequest:
    """Build the request that asks whether this run should happen."""
    return HttpRequest(
        method="POST",
        url=api_url.rstrip("/") + RUN_GATE_PATH,
        headers=build_authorized_headers(oidc_token),
        body="{}",
    )


def build_report_request(api_url: str, oidc_token: str, report_json: str) -> HttpRequest:
    """Build the request that posts the run report."""
    return HttpRequest(
        method="POST",
        url=api_url.rstrip("/") + RUN_REPORT_PATH,
        headers=build_authorized_headers(oidc_token),
        body=report_json,
    )
