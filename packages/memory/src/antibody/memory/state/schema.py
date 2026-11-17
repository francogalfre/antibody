from pydantic import AwareDatetime

from antibody.contracts.base.model import ContractModel


class GroupRecording(ContractModel):
    fingerprint: str
    seen_at: AwareDatetime
    pull_request_url: str | None = None
