"""Models for the state kept between runs."""

from typing import Literal

from pydantic import AwareDatetime, Field

from antibody.contracts.base.model import ContractModel


class SeenGroup(ContractModel):
    """A group Antibody has already handled."""

    fingerprint: str
    first_seen_at: AwareDatetime
    last_seen_at: AwareDatetime
    pull_request_url: str | None


class TrackedRule(ContractModel):
    """A rule Antibody added and keeps measuring."""

    path: str
    group_fingerprint: str
    created_at: AwareDatetime
    findings_before_count: int = Field(ge=0)
    findings_after_count: int | None = Field(ge=0)


class StateFile(ContractModel):
    """The whole state file."""

    version: Literal[1] = 1
    cursor: str | None = None
    seen_groups: tuple[SeenGroup, ...] = ()
    tracked_rules: tuple[TrackedRule, ...] = ()
