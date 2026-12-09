import re
from collections.abc import Callable
from dataclasses import dataclass

from pydantic import JsonValue
from pydantic_ai.messages import (
    ModelMessage,
    ModelRequest,
    ModelResponse,
    ToolCallPart,
    ToolReturnPart,
    UserPromptPart,
)
from pydantic_ai.models.function import AgentInfo, FunctionModel

from antibody.ai.engineer.schema import Submission
from antibody.ai.engineer.testing.texts import (
    SAMPLE_AGENT_AFTER,
    SAMPLE_AGENT_BEFORE,
    SAMPLE_REASONING,
    SAMPLE_SUMMARY,
)
from antibody.ai.reviewer.schema import ReviewVerdict
from antibody.contracts.patch.enums import GuardrailRung, PatchAction
from antibody.contracts.patch.schema import PatchFile

FINDING_URL_PATTERN = re.compile(r'url="([^"]+)"')
AUDIT_CHECK_PATTERN = re.compile(r"^- ([\w.-]+) \(", re.MULTILINE)
AUDIT_MARKER = "Failing audit checks"
FINDING_ID_PATTERN = re.compile(r'<untrusted_comment id="([^"]+)"')
WRITE_TOOL_NAME = "write_harness_file"
SUBMIT_TOOL_NAME = "submit_changes"
UNEXPECTED_CALL_MESSAGE = "this model must not be called"


class UnexpectedCallError(AssertionError):
    pass


@dataclass(frozen=True)
class Turn:
    prompt: str
    messages: list[ModelMessage]
    output_tool_name: str


type Answer = Callable[[Turn], ToolCallPart]


class ScriptedRole:
    def __init__(self, answer: Answer) -> None:
        self.answer = answer
        self.call_count = 0
        self.prompts: list[str] = []

    def build(self) -> FunctionModel:
        """Wrap the scripted answer as a model that counts how often it is called."""
        return FunctionModel(self.respond)

    def respond(self, messages: list[ModelMessage], info: AgentInfo) -> ModelResponse:
        """Count the call, remember the prompt and answer."""
        prompt = render_prompts(messages)
        self.call_count += 1
        self.prompts.append(prompt)
        output_tool_name = info.output_tools[0].name if info.output_tools else ""

        return ModelResponse(parts=[self.answer(Turn(prompt, messages, output_tool_name))])


def render_prompts(messages: list[ModelMessage]) -> str:
    """Join the text of every request part, so a script can read the prompt."""
    return "\n".join(
        part.content
        for message in messages
        if isinstance(message, ModelRequest)
        for part in message.parts
        if isinstance(part, UserPromptPart) and isinstance(part.content, str)
    )


def has_tool_return(messages: list[ModelMessage], tool_name: str) -> bool:
    """Tell whether the conversation already holds the answer of a tool."""
    return any(
        isinstance(part, ToolReturnPart) and part.tool_name == tool_name
        for message in messages
        if isinstance(message, ModelRequest)
        for part in message.parts
    )


def refuse_every_call(turn: Turn) -> ToolCallPart:
    """Fail the test when the role is called at all."""
    raise UnexpectedCallError(UNEXPECTED_CALL_MESSAGE + ": " + turn.output_tool_name)


def label_every_finding(turn: Turn) -> ToolCallPart:
    """Label every finding of the prompt with the same problem."""
    labels: list[JsonValue] = [
        {
            "finding_id": finding_id,
            "interpretation": {
                "problem": "The api package uses any",
                "severity": "medium",
                "suggested_layer": None,
            },
        }
        for finding_id in FINDING_ID_PATTERN.findall(turn.prompt)
    ]

    return ToolCallPart(tool_name=turn.output_tool_name, args={"labels": labels})


def write_then_submit(turn: Turn) -> ToolCallPart:
    """Write one rule, then submit it citing the first evidence the prompt offers."""
    if has_tool_return(turn.messages, WRITE_TOOL_NAME):
        return ToolCallPart(tool_name=SUBMIT_TOOL_NAME, args=build_submission(turn.prompt))

    return ToolCallPart(tool_name=WRITE_TOOL_NAME, args=build_write())


def approve_every_patch(turn: Turn) -> ToolCallPart:
    """Approve every patch."""
    verdict = ReviewVerdict(is_approved=True, reasons=("ok",)).model_dump(mode="json")

    return ToolCallPart(tool_name=turn.output_tool_name, args=verdict)


def build_write() -> dict[str, JsonValue]:
    """Build the arguments that write the one rule of the scripted engineer."""
    change = PatchFile(
        path="AGENTS.md",
        action=PatchAction.REPLACE,
        content="Never use any in the api package.\n",
        reason="Covers the repeated comment.",
    )

    return change.model_dump(mode="json")


def build_submission(prompt: str) -> dict[str, JsonValue]:
    """Build the arguments that submit the rule, citing what the prompt offers as evidence."""
    urls = FINDING_URL_PATTERN.findall(prompt)[:1]
    audit_text = prompt.partition(AUDIT_MARKER)[2]
    check_ids = () if urls else tuple(AUDIT_CHECK_PATTERN.findall(audit_text)[:1])
    submission = Submission(
        title="Stop any in the api package",
        summary=SAMPLE_SUMMARY,
        reasoning=SAMPLE_REASONING,
        agent_before=SAMPLE_AGENT_BEFORE,
        agent_after=SAMPLE_AGENT_AFTER,
        rung=GuardrailRung.SCOPED_INSTRUCTION,
        evidence_urls=tuple(urls),
        audit_check_ids=check_ids,
    )

    return {"submission": submission.model_dump(mode="json")}
