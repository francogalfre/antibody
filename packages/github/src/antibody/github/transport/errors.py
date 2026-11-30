class TransientGitHubError(Exception):
    pass


class SecondaryRateLimitError(TransientGitHubError):
    def __init__(self, message: str, retry_after_in_seconds: float) -> None:
        super().__init__(message)
        self.retry_after_in_seconds = retry_after_in_seconds


class GitHubRequestError(Exception):
    pass


class RateLimitExhaustedError(GitHubRequestError):
    def __init__(self, message: str, retry_after_in_seconds: float) -> None:
        super().__init__(message)
        self.retry_after_in_seconds = retry_after_in_seconds


class ProtectedBranchError(Exception):
    pass
