from dataclasses import replace

from antibody.ai.engineer.messages import NO_OP_REASON
from antibody.ai.engineer.schema import CoChange, EngineerDependencies, SearchHit
from antibody.ai.engineer.stage import stage_file
from antibody.contracts.patch.enums import PatchAction
from antibody.contracts.patch.schema import PatchFile

CURRENT_TEXT = "Use type hints."


class SingleFileReader:
    def read_file(self, path: str) -> str | None:
        """Return the current text for AGENTS.md only."""
        return CURRENT_TEXT if path == "AGENTS.md" else None

    def list_files(self, directory: str) -> tuple[str, ...]:
        """Return the one file when it sits under the directory."""
        return tuple(path for path in ("AGENTS.md",) if path.startswith(f"{directory}/"))

    def search_code(self, query: str) -> tuple[SearchHit, ...]:
        """Return a hit only for the text of the one file."""
        return (SearchHit(path="AGENTS.md", line=1, text=query),) if query in CURRENT_TEXT else ()

    def read_history(self, path: str | None) -> tuple[CoChange, ...]:
        """Return one entry named after the path asked about."""
        return (CoChange(path=path or "AGENTS.md", changed_together_count=1),)


def build_change(path: str, content: str) -> PatchFile:
    return PatchFile(path=path, action=PatchAction.REPLACE, content=content, reason="Test.")


def test_a_refused_path_names_the_writable_files(dependencies: EngineerDependencies) -> None:
    outcome = stage_file(dependencies, build_change("package.json", "{}"))

    assert not outcome.is_staged
    assert outcome.refusal_reason is not None
    assert "AGENTS.md" in outcome.refusal_reason
    assert "substitute" in outcome.refusal_reason


def test_a_file_identical_to_the_current_one_is_refused(
    dependencies: EngineerDependencies,
) -> None:
    reading = replace(dependencies, repository_reader=SingleFileReader())

    outcome = stage_file(reading, build_change("AGENTS.md", CURRENT_TEXT))

    assert not outcome.is_staged
    assert outcome.refusal_reason == NO_OP_REASON
