from antibody.contracts.configuration.enums import ModelProvider
from antibody.contracts.finding.enums import Severity
from antibody.contracts.harness.enums import HarnessLayer

MODEL_KEY_VARIABLES: dict[ModelProvider, str] = {
    ModelProvider.OPENROUTER: "OPENROUTER_API_KEY",
    ModelProvider.VERCEL_AI_GATEWAY: "VERCEL_AI_GATEWAY_API_KEY",
}

DECISION_KEY_VARIABLE = "TYPESAFE_API_KEY"

SENSITIVE_LAYERS = frozenset({HarnessLayer.HOOKS_AND_CI, HarnessLayer.VERIFICATION})

REJECTED_PULL_REQUEST_REASON = "Closed without a merge by a maintainer."
REJECTED_TOPIC_REASON = "A pull request on this topic was closed without a merge before."
MAXIMUM_REPOSITORY_PATHS = 20_000
FAILING_CHECKS_PER_CASE_MAX_COUNT = 2
SEVERITY_WEIGHTS: dict[Severity, int] = {Severity.LOW: 1, Severity.MEDIUM: 2, Severity.HIGH: 3}
VACCINE_FIRST_REASON = (
    "The repository is not vaccinated yet, so this run built the initial vaccine. "
    "This group waits for the next run."
)
