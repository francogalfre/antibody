from antibody.action.artifact.schema import TrialBundle, UndeterminedRun
from antibody.action.steps.judge.verdicts import replace_verdicts
from antibody.ai.judge.decision import try_judge_with_decision_model
from antibody.ai.judge.schema import DecisionJudgeRequest
from antibody.ai.shared.budget.schema import SequentialBudget
from antibody.ai.shared.models.schema import ModelAssignment
from antibody.contracts.trial.schema import JudgeVerdict


async def judge_undetermined_run(
    bundle: TrialBundle, run: UndeterminedRun, decision: ModelAssignment, budget: SequentialBudget
) -> JudgeVerdict | None:
    """Ask the decision model about one run that no check could decide.

    Args:
        bundle: The trial artifact, which holds the problem statement.
        run: The run and the excerpt of its agent report.
        decision: The decision model assignment.
        budget: The budget of the step.

    Returns:
        A model verdict, or None when the decision model could not answer.
    """
    return await try_judge_with_decision_model(
        DecisionJudgeRequest(
            problem_statement=bundle.problem_statement,
            report_excerpt=run.report_excerpt,
            decision=decision,
            budget=budget,
        )
    )


async def rejudge_bundle(
    bundle: TrialBundle, decision: ModelAssignment, budget: SequentialBudget
) -> TrialBundle:
    """Decide the undetermined runs with the decision model and count the sides again.

    Args:
        bundle: The trial artifact written by the trial step.
        decision: The decision model assignment.
        budget: The budget of the step.

    Returns:
        The bundle with new verdicts and counts. Runs the model could not answer stay undetermined.
    """
    replacements: dict[int, dict[int, JudgeVerdict]] = {}
    unanswered: list[UndeterminedRun] = []

    for run in bundle.undetermined_runs:
        verdict = await judge_undetermined_run(bundle, run, decision, budget)

        if verdict is None:
            unanswered.append(run)
            continue

        replacements.setdefault(run.result_index, {})[run.verdict_index] = verdict

    results = tuple(
        replace_verdicts(result, replacements.get(index, {}))
        for index, result in enumerate(bundle.results)
    )

    return bundle.model_copy(update={"results": results, "undetermined_runs": tuple(unanswered)})
