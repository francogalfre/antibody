from dataclasses import dataclass

from antibody.agent.budget.schema import SequentialBudget
from antibody.agent.judge.decide import decide_if_problem_repeated
from antibody.agent.judge.schema import JudgeRequest
from antibody.agent.preset.schema import ModelAssignment
from antibody.contracts.trial.schema import JudgeVerdict
from antibody.trial.compare.schema import RunToJudge


@dataclass(frozen=True)
class ModelTrialJudge:
    judge: ModelAssignment
    budget: SequentialBudget
    rubric: str

    async def judge_run(self, run: RunToJudge) -> JudgeVerdict:
        """Ask the judge model whether the problem of the group came back in one run."""
        return await decide_if_problem_repeated(
            JudgeRequest(
                signal=None,
                original_comment=self.rubric,
                trial_output=run.agent_report.output_excerpt,
                judge=self.judge,
                budget=self.budget,
            )
        )
