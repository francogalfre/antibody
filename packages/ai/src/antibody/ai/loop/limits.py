from antibody.contracts.patch.enums import GuardrailRung

MAXIMUM_REVISIONS_PER_CASE = 3
LIGHT_ENGINEER_RUNGS = frozenset(
    {
        GuardrailRung.SCOPED_INSTRUCTION,
        GuardrailRung.REVIEWER_CONFIGURATION,
        GuardrailRung.DELETE,
        GuardrailRung.REPOSITORY_SKILL,
    }
)
