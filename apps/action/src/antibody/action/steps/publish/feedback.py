from urllib.parse import urlencode

from antibody.action.steps.publish.limits import FEEDBACK_PATH


def build_feedback_url(api_url: str, repository: str) -> str:
    """Build the dashboard feedback link for a repository, or "" when no web app is set."""
    if not api_url:
        return ""

    query = urlencode({"repository": repository})

    return f"{api_url.rstrip('/')}{FEEDBACK_PATH}?{query}"
