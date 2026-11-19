from collections.abc import Callable

from antibody.contracts.finding.enums import FindingSource
from antibody.contracts.finding.schema import Finding
from antibody.sources.bot.parse import parse_bot_comment
from antibody.sources.candidate.schema import Candidate
from antibody.sources.ci.parse import parse_check_failure
from antibody.sources.coderabbit.parse import parse_coderabbit_comment
from antibody.sources.copilot.parse import parse_copilot_comment
from antibody.sources.greptile.parse import parse_greptile_comment
from antibody.sources.humans.parse import parse_human_comment

type Parser = Callable[[Candidate, str], Finding | None]

PARSERS: dict[FindingSource, Parser] = {
    FindingSource.CODERABBIT: parse_coderabbit_comment,
    FindingSource.GREPTILE: parse_greptile_comment,
    FindingSource.COPILOT: parse_copilot_comment,
    FindingSource.BOT: parse_bot_comment,
    FindingSource.HUMAN: parse_human_comment,
    FindingSource.CI: parse_check_failure,
}
