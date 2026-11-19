from antibody.action.environment.schema import StepEnvironment
from antibody.action.oidc.request import build_report_request
from antibody.action.oidc.schema import HttpTransport
from antibody.action.oidc.token import fetch_oidc_token
from antibody.contracts.report.schema import RunReport


def post_run_report(
    environment: StepEnvironment, transport: HttpTransport, report: RunReport
) -> bool:
    """Post the run report to the Antibody API, when an API url is configured."""
    if not environment.api_url:
        return False

    oidc_token = fetch_oidc_token(environment, transport)
    transport.send(build_report_request(environment.api_url, oidc_token, report.model_dump_json()))

    return True
