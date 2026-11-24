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
