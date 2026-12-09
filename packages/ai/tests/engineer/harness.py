from dataclasses import replace

from pydantic_ai import RunContext
from pydantic_ai.models.test import TestModel
from pydantic_ai.usage import RunUsage

from antibody.ai.engineer.case import render_case_prefix
from antibody.ai.engineer.harness import list_harness, write_harness_file
from antibody.ai.engineer.limits import HARNESS_ENTRIES_MAX_COUNT, PREFIX_HARNESS_PATHS_MAX_COUNT
from antibody.ai.engineer.messages import ALREADY_STAGED_REASON, MEMORY_WHOLE_WRITE_REASON
from antibody.ai.engineer.paths import MEMORY_PATH
from antibody.ai.engineer.schema import EngineerDependencies, HarnessEntry, HarnessInventory
from antibody.contracts.case.schema import CaseFile
from antibody.contracts.harness.enums import HarnessFileKind
from antibody.contracts.harness.schema import HarnessFile
from antibody.contracts.patch.enums import PatchAction

EXTRA_FILES_COUNT = 25


class ManyFilesCatalog:
    def list_harness(self) -> HarnessInventory:
        """Return more entries than the listing cap."""
        entries = tuple(
            HarnessEntry(path=f"rules/{number}.md", kind=HarnessFileKind.AGENTS_INSTRUCTIONS)
            for number in range(HARNESS_ENTRIES_MAX_COUNT + EXTRA_FILES_COUNT)
        )

        return HarnessInventory(entries=entries, detected_tools=())


def test_list_harness_caps_the_entries_and_reports_the_total(
    dependencies: EngineerDependencies,
) -> None:
    many = replace(dependencies, harness_catalog=ManyFilesCatalog())
    run_context = RunContext(deps=many, model=TestModel(), usage=RunUsage())

    listing = list_harness(run_context)

    assert len(listing.entries) == HARNESS_ENTRIES_MAX_COUNT
    assert listing.total_entry_count == HARNESS_ENTRIES_MAX_COUNT + EXTRA_FILES_COUNT


def test_the_case_prefix_caps_the_harness_paths_and_counts_the_rest(case_file: CaseFile) -> None:
    files = tuple(
        HarnessFile(
            path=f"rules/{number}.md", kind=HarnessFileKind.AGENTS_INSTRUCTIONS, content="x"
        )
        for number in range(PREFIX_HARNESS_PATHS_MAX_COUNT + EXTRA_FILES_COUNT)
    )

    prefix = render_case_prefix(case_file.model_copy(update={"harness_files": files}))

    assert f"rules/{PREFIX_HARNESS_PATHS_MAX_COUNT - 1}.md" in prefix
    assert f"rules/{PREFIX_HARNESS_PATHS_MAX_COUNT}.md" not in prefix
    assert f"- {EXTRA_FILES_COUNT} more, see list_harness" in prefix


def test_the_memory_file_is_never_written_whole(dependencies: EngineerDependencies) -> None:
    run_context = RunContext(deps=dependencies, model=TestModel(), usage=RunUsage())

    for path in (MEMORY_PATH, f"./{MEMORY_PATH}"):
        outcome = write_harness_file(run_context, path, PatchAction.REPLACE, "Test.", "# x\n")

        assert not outcome.is_staged
        assert outcome.refusal_reason == MEMORY_WHOLE_WRITE_REASON

    assert MEMORY_PATH not in dependencies.staged.files


def test_other_harness_files_are_still_written(dependencies: EngineerDependencies) -> None:
    run_context = RunContext(deps=dependencies, model=TestModel(), usage=RunUsage())

    outcome = write_harness_file(run_context, "AGENTS.md", PatchAction.REPLACE, "Test.", "# x\n")

    assert outcome.is_staged


def test_a_second_write_to_the_same_path_is_refused(dependencies: EngineerDependencies) -> None:
    run_context = RunContext(deps=dependencies, model=TestModel(), usage=RunUsage())

    first = write_harness_file(run_context, "AGENTS.md", PatchAction.REPLACE, "Test.", "# x\n")
    second = write_harness_file(run_context, "AGENTS.md", PatchAction.REPLACE, "Test.", "# x\n")

    assert first.is_staged
    assert not second.is_staged
    assert second.refusal_reason == ALREADY_STAGED_REASON


def test_a_refused_write_does_not_use_up_the_path(dependencies: EngineerDependencies) -> None:
    run_context = RunContext(deps=dependencies, model=TestModel(), usage=RunUsage())

    refused = write_harness_file(run_context, ".env", PatchAction.REPLACE, "Test.", "# x\n")
    allowed = write_harness_file(run_context, "AGENTS.md", PatchAction.REPLACE, "Test.", "# x\n")

    assert not refused.is_staged
    assert allowed.is_staged


def test_a_write_with_missing_content_is_refused_with_what_to_fix(
    dependencies: EngineerDependencies,
) -> None:
    run_context = RunContext(deps=dependencies, model=TestModel(), usage=RunUsage())

    outcome = write_harness_file(run_context, "AGENTS.md", PatchAction.CREATE, "Covers.")

    assert not outcome.is_staged
    assert outcome.refusal_reason is not None
    assert "content" in outcome.refusal_reason
