import pytest

from antibody.ai.memory.file.errors import MemoryVerbatimCopyError
from antibody.ai.memory.file.limits import MAXIMUM_LINES_PER_SECTION
from antibody.ai.memory.rejected.check import was_topic_rejected
from antibody.ai.memory.rejected.record import record_rejected_proposal
from antibody.ai.memory.rejected.schema import RejectedProposal
from antibody.contracts.memory.enums import MemorySectionName
from antibody.contracts.memory.schema import MemoryFile, MemorySection


def build_memory(rejected_lines: tuple[str, ...] = ()) -> MemoryFile:
    return MemoryFile(
        sections=tuple(
            MemorySection(
                name=name, lines=rejected_lines if name == MemorySectionName.REJECTED else ()
            )
            for name in MemorySectionName
        )
    )


def read_rejected(memory: MemoryFile) -> tuple[str, ...]:
    return next(
        section.lines for section in memory.sections if section.name == MemorySectionName.REJECTED
    )


def build_proposal(title: str = "Antibody: stop `any` in the API") -> RejectedProposal:
    return RejectedProposal(
        pull_request_title=title, reason="the team prefers review over a lint rule here"
    )


def test_rejection_is_recorded_in_antibodys_own_words() -> None:
    memory = record_rejected_proposal(build_memory(), build_proposal())

    assert read_rejected(memory) == (
        "stop `any` in the API | rejected because: the team prefers review over a lint rule here",
    )


def test_a_recorded_topic_is_reported_as_rejected() -> None:
    memory = record_rejected_proposal(build_memory(), build_proposal())

    assert was_topic_rejected(memory, "Antibody: Stop any in the API")
    assert not was_topic_rejected(memory, "Antibody: guard empty carts")


def test_an_empty_memory_has_no_rejected_topics() -> None:
    assert not was_topic_rejected(build_memory(), "Antibody: stop any in the API")


def test_the_oldest_line_is_dropped_when_the_section_is_full() -> None:
    limit = MAXIMUM_LINES_PER_SECTION[MemorySectionName.REJECTED]
    full = build_memory(tuple(f"topic {number} | rejected because: no" for number in range(limit)))

    memory = record_rejected_proposal(full, build_proposal())

    lines = read_rejected(memory)
    assert len(lines) == limit
    assert lines[0].startswith("topic 1")
    assert lines[-1].startswith("stop `any`")


def test_a_reason_copied_from_a_comment_is_refused() -> None:
    comment = "the team prefers review over a lint rule here, please close this"
    proposal = build_proposal().model_copy(update={"comment_bodies": (comment,)})

    with pytest.raises(MemoryVerbatimCopyError):
        record_rejected_proposal(build_memory(), proposal)
