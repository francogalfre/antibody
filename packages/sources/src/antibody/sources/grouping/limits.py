from antibody.contracts.finding.enums import FindingSource

EMBEDDING_MODEL_NAME = "BAAI/bge-small-en-v1.5"
COSINE_DISTANCE_THRESHOLD = 0.30
MINIMUM_VECTORS_TO_CLUSTER = 2
MAXIMUM_FINDINGS_TO_GROUP = 400
LABEL_MAXIMUM_LENGTH_IN_CHARACTERS = 120
GROUP_IDENTIFIER_LENGTH_IN_CHARACTERS = 12
SOURCE_LABEL_NAMES: dict[FindingSource, str] = {
    FindingSource.CODERABBIT: "CodeRabbit",
    FindingSource.GREPTILE: "Greptile",
    FindingSource.COPILOT: "Copilot",
    FindingSource.BOT: "Bot",
    FindingSource.HUMAN: "Reviewer",
    FindingSource.CI: "CI",
}
NEUTRAL_LABEL_WITH_PATH = "Repeated {source} feedback on {path}"
NEUTRAL_LABEL_WITHOUT_PATH = "Repeated {source} feedback"
LABEL_FOLDER_SUFFIX = " in {folder}"
LABEL_MINIMUM_PROBLEM_LENGTH_IN_CHARACTERS = 30
LABEL_DISTINCT_SUFFIX_WITH_COUNT = " ({count} pull requests)"
LABEL_DISTINCT_SUFFIX_WITH_FINGERPRINT = " ({fingerprint})"
LABEL_FINGERPRINT_LENGTH_IN_CHARACTERS = 6
UBIQUITOUS_PULL_REQUEST_FRACTION = 0.6
MINIMUM_PULL_REQUESTS_FOR_UBIQUITY = 10
ENVIRONMENT_NOISE_REASON = (
    "Appears on most pull requests, so it is a runner or environment problem, not a coding "
    "agent mistake."
)
