from antibody.contracts.state.enums import AntibodyEffect
from antibody.sources.measure.limits import (
    INEFFECTIVE_FINDINGS_THRESHOLD,
    MINIMUM_DAYS_TO_JUDGE_EFFECTIVE,
)


def decide_effect(findings_after_count: int, days_since_merge: int) -> AntibodyEffect:
    """Decide whether an antibody worked.

    Args:
        findings_after_count: Matching findings created after the merge.
        days_since_merge: Whole days since the pull request merged.

    Returns:
        Ineffective once the matching findings continued past the threshold, effective when
        enough days passed without that, pending when there is not enough data yet.
    """
    if findings_after_count >= INEFFECTIVE_FINDINGS_THRESHOLD:
        return AntibodyEffect.INEFFECTIVE

    if days_since_merge >= MINIMUM_DAYS_TO_JUDGE_EFFECTIVE:
        return AntibodyEffect.EFFECTIVE

    return AntibodyEffect.PENDING
