from dataclasses import replace

from pydantic_ai import RunContext
from pydantic_ai.models.test import TestModel
from pydantic_ai.usage import RunUsage

from antibody.ai.engineer.case import render_case_prefix
from antibody.ai.engineer.harness import list_harness
from antibody.ai.engineer.limits import HARNESS_ENTRIES_MAX_COUNT, PREFIX_HARNESS_PATHS_MAX_COUNT
from antibody.ai.engineer.schema import EngineerDependencies, HarnessEntry, HarnessInventory
from antibody.contracts.case.schema import CaseFile
from antibody.contracts.harness.enums import HarnessFileKind
from antibody.contracts.harness.schema import HarnessFile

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
