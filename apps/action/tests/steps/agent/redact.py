from antibody.action.steps.agent.redact import redact_group, redact_report
from antibody.action.testing.builders import COMMENT_BODY, build_bundle, build_group


def test_redacted_group_has_no_comment_text_but_keeps_the_reader_words() -> None:
    group = build_group((1, 2, 3))

    redacted = redact_group(group)

    assert COMMENT_BODY in group.model_dump_json()
    assert COMMENT_BODY not in redacted.model_dump_json()
    assert redacted.findings[0].interpretation == group.findings[0].interpretation


def test_redacted_report_has_no_comment_text() -> None:
    bundle = build_bundle((), (build_group((1, 2)),))

    assert COMMENT_BODY in bundle.report.model_dump_json()
    assert COMMENT_BODY not in redact_report(bundle.report).model_dump_json()
