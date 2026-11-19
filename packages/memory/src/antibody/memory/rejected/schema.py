from antibody.contracts.base.model import ContractModel


class RejectedProposal(ContractModel):
    pull_request_title: str
    reason: str
    comment_bodies: tuple[str, ...] = ()
