SAMPLE_SUMMARY = (
    "Reviewers kept asking for the same rule in the api package, and nothing enforced it. "
    "One scoped instruction now says it next to the code, so agents see it while they work."
)
SAMPLE_REASONING = (
    "A scoped instruction is the smallest change that reaches the agents working in that folder.\n"
    "- A lint rule: rejected, the repository has no linter for this language yet."
)
SAMPLE_AGENT_BEFORE = (
    "An agent editing the api package guessed the convention and reviewers fixed it."
)
SAMPLE_AGENT_AFTER = (
    "The agent reads the scoped rule next to the api code and follows it first time."
)
