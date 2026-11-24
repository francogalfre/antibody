from collections.abc import Iterator
from pathlib import Path

import pytest
from pydantic_ai.models import override_allow_model_requests

from antibody.action.pipeline import run_pipeline
from antibody.action.steps.agent.schema import AgentServices
from antibody.action.steps.schema import PipelineTools
from antibody.action.testing.builders import NOW, build_context
from antibody.action.testing.client import FakeGitHubClient
from antibody.action.testing.embedder import ConstantEmbedder
from antibody.action.testing.model import (
    ScriptedRole,
    approve_every_patch,
    label_every_finding,
    refuse_every_call,
    write_then_submit,
)
from antibody.action.testing.transport import FakeHttpTransport
from antibody.ai.budget.schema import ModelPrices
from antibody.ai.models.schema import ModelAssignment, RoleAssignments
from antibody.ai.research.fake import FakeDocumentationClient, FakeRegistryClient
from antibody.contracts.state.schema import StateFile
from antibody.github.collect.schema import (
    Actor,
    Comment,
    Connection,
    PullRequestAuthorship,
    PullRequestIssueComments,
)
from antibody.memory.state.write import write_state_file
from antibody.memory.storage.local import LocalTextFileSystem

AGENTS_TEXT = "# Rules\n\nNever use any in the api package, it hides type errors.\n"
PRICES = ModelPrices(1.0, 1.0)


class Scripts:
    def __init__(self) -> None:
        self.reader = ScriptedRole(label_every_finding)
        self.engineer = ScriptedRole(write_then_submit)
        self.reviewer = ScriptedRole(approve_every_patch)
        self.judge = ScriptedRole(refuse_every_call)

    def build_services(self) -> AgentServices:
        """Wire every role to its scripted model and the research clients to fakes."""
        return AgentServices(
            roles=RoleAssignments(
                reader=ModelAssignment(model=self.reader.build(), prices=PRICES),
                engineer=ModelAssignment(model=self.engineer.build(), prices=PRICES),
                reviewer=ModelAssignment(model=self.reviewer.build(), prices=PRICES),
                judge=ModelAssignment(model=self.judge.build(), prices=PRICES),
            ),
            documentation_client=FakeDocumentationClient("docs"),
            registry_client=FakeRegistryClient("1.0.0"),
        )

    def count_calls(self) -> int:
        """Count the calls every role received."""
        return sum(
            script.call_count for script in (self.reader, self.engineer, self.reviewer, self.judge)
        )


@pytest.fixture(autouse=True)
def forbid_model_requests() -> Iterator[None]:
    with override_allow_model_requests(allow_model_requests=False):
        yield


def build_pull_request(number: int) -> PullRequestIssueComments:
    comment = Comment(
        id=f"c{number}",
        author=Actor.model_validate({"login": "maintainer", "__typename": "User"}),
        author_association="MEMBER",
        body="Please stop using any in the api package.",
        created_at=NOW,
        url=f"https://github.com/acme/widgets/pull/{number}#c{number}",
    )

    return PullRequestIssueComments(
        number=number,
        url=f"https://github.com/acme/widgets/pull/{number}",
        updated_at=NOW,
        comments=Connection[Comment](nodes=(comment,)),
    )


def prepare_checkout(directory: Path, *, is_vaccinated: bool) -> None:
    (directory / "AGENTS.md").write_text(AGENTS_TEXT)
    (directory / "package.json").write_text('{"dependencies": {"react": "19.0.0"}}')
    (directory / "src").mkdir()
    (directory / "src" / "main.py").write_text("print('hello')\n")

    write_state_file(LocalTextFileSystem(), directory, StateFile(is_vaccinated=is_vaccinated))


async def run_dry(directory: Path, client: FakeGitHubClient, scripts: Scripts) -> None:
    tools = PipelineTools(client, FakeHttpTransport(), ConstantEmbedder(), scripts.build_services())

    await run_pipeline(build_context(directory), tools, is_dry_run=True)


async def test_the_initial_vaccine_runs_the_engineer_and_never_the_reader(tmp_path: Path) -> None:
    prepare_checkout(tmp_path, is_vaccinated=False)
    scripts = Scripts()
    client = FakeGitHubClient()

    await run_dry(tmp_path, client, scripts)

    assert scripts.reader.call_count == 0
    assert scripts.engineer.call_count >= 1
    assert scripts.reviewer.call_count >= 1
    assert client.write_calls == []
    assert any("Audit score" in prompt for prompt in scripts.engineer.prompts)


async def test_no_findings_means_no_model_call(tmp_path: Path) -> None:
    prepare_checkout(tmp_path, is_vaccinated=True)
    scripts = Scripts()

    await run_dry(tmp_path, FakeGitHubClient(), scripts)

    assert scripts.count_calls() == 0


async def test_findings_that_do_not_recur_never_reach_the_engineer(tmp_path: Path) -> None:
    prepare_checkout(tmp_path, is_vaccinated=True)
    scripts = Scripts()
    client = FakeGitHubClient(comments=(build_pull_request(1),))

    await run_dry(tmp_path, client, scripts)

    assert scripts.engineer.call_count == 0
    assert scripts.reviewer.call_count == 0
    assert scripts.judge.call_count == 0


async def test_a_recurring_group_reaches_the_engineer_with_every_new_signal(
    tmp_path: Path,
) -> None:
    prepare_checkout(tmp_path, is_vaccinated=True)
    scripts = Scripts()
    client = FakeGitHubClient(
        comments=tuple(build_pull_request(number) for number in (1, 2, 3)),
        authorships=(
            PullRequestAuthorship(
                pull_request_number=1,
                author_login="copilot-swe-agent",
                commit_messages=(),
            ),
            PullRequestAuthorship(pull_request_number=2, author_login=None, commit_messages=()),
        ),
    )

    await run_dry(tmp_path, client, scripts)

    prompt = scripts.engineer.prompts[0]
    assert scripts.reader.call_count == 1
    assert "Findings authored by coding agents: 1 of 3" in prompt
    assert "AGENTS.md (similarity" in prompt
    assert "First guess of the cause: ignored_instruction" in prompt
    assert any(call.startswith("authorship") for call in client.read_calls)
    assert client.write_calls == []
