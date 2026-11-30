from antibody.action.steps.publish.feedback import build_feedback_url


def test_no_web_app_means_no_feedback_link() -> None:
    assert build_feedback_url("", "acme/widgets") == ""


def test_feedback_link_names_the_repository_on_the_dashboard() -> None:
    url = build_feedback_url("https://antibody.example/", "acme/widgets")

    assert url == "https://antibody.example/feedback?repository=acme%2Fwidgets"
