from antibody.ai.shared.safety.block import escape_untrusted_text
from antibody.contracts.finding.schema import Finding


def render_finding(finding: Finding) -> str:
    """Render one finding as a quoted data block.

    Args:
        finding: The finding to quote.

    Returns:
        An untrusted_comment block holding the escaped comment body.
    """
    location = escape_untrusted_text(f"{finding.path}:{finding.line}") if finding.path else ""

    problem = finding.interpretation.problem if finding.interpretation else ""

    opening = (
        f'<untrusted_comment id="{escape_untrusted_text(finding.id)}" '
        f'source="{finding.source.value}" location="{location}" '
        f'url="{escape_untrusted_text(finding.url)}" '
        f'reader_label="{escape_untrusted_text(problem)}">'
    )

    return f"{opening}\n{escape_untrusted_text(finding.body)}\n</untrusted_comment>"
