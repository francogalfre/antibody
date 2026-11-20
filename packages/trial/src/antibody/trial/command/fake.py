from antibody.trial.command.schema import CommandOutcome, CommandRequest

SUCCESS_OUTCOME = CommandOutcome(
    exit_code=0, standard_output="", standard_error="", is_timed_out=False
)


class ScriptedCommandRunner:
    def __init__(self, outcomes: list[CommandOutcome] | None = None) -> None:
        self.outcomes: list[CommandOutcome] = list(outcomes or [])
        self.requests: list[CommandRequest] = []

    def run_command(self, request: CommandRequest) -> CommandOutcome:
        """Record the request and return the next scripted outcome, or a success.

        Args:
            request: The command that would have run.

        Returns:
            The next scripted outcome, or an empty success when none is left.
        """
        self.requests.append(request)

        if not self.outcomes:
            return SUCCESS_OUTCOME

        return self.outcomes.pop(0)
