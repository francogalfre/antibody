import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
TEMPLATE = (ROOT / "apps/action/template/workflow.yml").read_text()
SKILL_COPY = (ROOT / "packages/skills/setup/references/workflow.yml").read_text()

JOB_TIMEOUTS_IN_MINUTES = {"collect": 20, "agent": 45, "trial": 60, "publish": 15}


def read_job(name: str) -> str:
    match = re.search(rf"\n  {name}:\n(.*?)(?=\n  [a-z]+:\n|\Z)", TEMPLATE, re.DOTALL)
    assert match is not None

    return match.group(1)


def test_every_job_has_its_timeout() -> None:
    for name, minutes in JOB_TIMEOUTS_IN_MINUTES.items():
        assert f"timeout-minutes: {minutes}\n" in read_job(name)


def test_the_trial_job_holds_no_model_key() -> None:
    trial = read_job("trial")

    assert "ANTIBODY_MODEL_KEY" not in trial
    assert "ANTIBODY_CODING_AGENT_TOKEN" in trial


def test_only_the_agent_job_holds_the_model_key() -> None:
    for name in ("collect", "trial", "publish"):
        assert "ANTIBODY_MODEL_KEY" not in read_job(name)

    assert "ANTIBODY_MODEL_KEY" in read_job("agent")


def test_the_agent_and_publish_jobs_get_the_api_url_placeholder() -> None:
    assert "ANTIBODY_API_URL: __ANTIBODY_API_URL__" in read_job("agent")
    assert "ANTIBODY_API_URL: __ANTIBODY_API_URL__" in read_job("publish")
    assert "ANTIBODY_API_URL" not in read_job("trial")


def test_the_setup_skill_carries_the_same_template() -> None:
    assert SKILL_COPY == TEMPLATE


def test_the_decision_key_never_shares_a_step_with_the_coding_agent_token() -> None:
    steps = read_job("trial").split("      - uses: ")[1:]

    assert any("step: judge" in step and "ANTIBODY_DECISION_KEY" in step for step in steps)
    assert not any(
        "ANTIBODY_DECISION_KEY" in step and "ANTIBODY_CODING_AGENT_TOKEN" in step for step in steps
    )


def test_the_trial_step_runs_before_the_judge_step() -> None:
    trial = read_job("trial")

    assert trial.index("step: trial") < trial.index("step: judge")
    assert trial.index("step: judge") < trial.index("antibody-trial")


def test_only_the_agent_and_trial_jobs_hold_the_decision_key() -> None:
    for name in ("collect", "publish"):
        assert "ANTIBODY_DECISION_KEY" not in read_job(name)

    assert "ANTIBODY_DECISION_KEY" in read_job("agent")


def test_only_the_agent_job_holds_the_context7_key() -> None:
    for name in ("collect", "trial", "publish"):
        assert "ANTIBODY_CONTEXT7_KEY" not in read_job(name)

    assert "secrets.ANTIBODY_CONTEXT7_KEY" in read_job("agent")
