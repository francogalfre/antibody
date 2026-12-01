from antibody.trial.command.schema import CommandOutcome, CommandRequest


class SilentCommandRunner:
    def run_command(self, request: CommandRequest) -> CommandOutcome:
        """End every command successfully with no output, so nothing runs in an evaluation."""
        del request

        return CommandOutcome(
            exit_code=0, standard_output="", standard_error="", is_timed_out=False
        )
