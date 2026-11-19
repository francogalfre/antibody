from antibody.agent.tools.enums import CheckKind
from antibody.contracts.patch.enums import GuardrailRung
from antibody.contracts.trial.enums import JudgeMethod, TrialAgent
from antibody.trial.check.limits import CHECK_TIMED_OUT_EXCERPT
from antibody.trial.command.defaults import STARTUP_FAILED_MESSAGE

CODING_AGENT_VARIABLES: dict[TrialAgent, str] = {
    TrialAgent.CLAUDE_CODE: "CLAUDE_CODE_OAUTH_TOKEN",
    TrialAgent.CODEX: "OPENAI_API_KEY",
}

CHECK_KIND_BY_RUNG: dict[GuardrailRung, CheckKind] = {
    GuardrailRung.LINT_RULE: CheckKind.LINT,
    GuardrailRung.TYPE_OR_STRUCTURE: CheckKind.TYPES,
    GuardrailRung.VERIFICATION: CheckKind.TESTS,
}

JUDGE_METHOD_BY_CHECK_KIND: dict[CheckKind, JudgeMethod] = {
    CheckKind.LINT: JudgeMethod.LINT_RULE,
    CheckKind.TYPES: JudgeMethod.TEST,
    CheckKind.TESTS: JudgeMethod.TEST,
}

INCONCLUSIVE_EXCERPTS = (CHECK_TIMED_OUT_EXCERPT, STARTUP_FAILED_MESSAGE)
NO_SIGNAL_EXPLANATION = "No lint, type or test check can decide this run, so it is not counted."
CODING_AGENT_UNAVAILABLE_NOTE = (
    "The trial did not run: the coding agent CLI is not installed in the trial job."
)
NO_TASK_NOTE = "The trial did not run: no old pull request of this group has a commit to repeat."

TASK_CANDIDATES_MAX_COUNT = 5
FIELD_SEPARATOR = "\x1f"
RECORD_SEPARATOR = "\x1e"
TASK_LOG_FORMAT = "--format=%H%x1f%P%x1f%s%x1f%b%x1e"
