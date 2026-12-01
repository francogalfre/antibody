from datetime import UTC, datetime
from pathlib import Path

from antibody.ai.memory.state.read import read_state_file
from antibody.ai.memory.state.schema import GroupRecording
from antibody.ai.memory.state.update import advance_cursor, has_seen_group_unchanged, record_group
from antibody.ai.memory.state.write import write_state_file
from antibody.ai.memory.storage.fake import InMemoryTextFileSystem
from antibody.ai.memory.storage.local import LocalTextFileSystem
from antibody.contracts.state.schema import StateFile

REPOSITORY = Path("/repository")
SEEN_AT = datetime(2026, 1, 1, tzinfo=UTC)


def test_missing_state_file_reads_as_empty_state() -> None:
    assert read_state_file(InMemoryTextFileSystem(), REPOSITORY) == StateFile()


def test_state_round_trips_through_the_file_system() -> None:
    file_system = InMemoryTextFileSystem()
    state = record_group(
        advance_cursor(StateFile(), "cursor-1"),
        GroupRecording(fingerprint="abc", seen_at=SEEN_AT, pull_request_url="https://x/pull/1"),
    )
    write_state_file(file_system, REPOSITORY, state)
    assert read_state_file(file_system, REPOSITORY) == state


def test_write_goes_through_a_temporary_file_that_is_renamed() -> None:
    file_system = InMemoryTextFileSystem()
    write_state_file(file_system, REPOSITORY, StateFile())
    assert file_system.written_paths == [REPOSITORY / ".antibody/state.json.tmp"]
    assert list(file_system.texts_by_path) == [REPOSITORY / ".antibody/state.json"]


def test_temporary_file_is_synced_before_the_rename() -> None:
    file_system = InMemoryTextFileSystem()
    write_state_file(file_system, REPOSITORY, StateFile())
    assert file_system.synced_paths == [REPOSITORY / ".antibody/state.json.tmp"]


def test_real_file_system_write_leaves_no_temporary_file(tmp_path: Path) -> None:
    write_state_file(LocalTextFileSystem(), tmp_path, StateFile(cursor="c"))
    assert sorted(path.name for path in (tmp_path / ".antibody").iterdir()) == ["state.json"]
    assert read_state_file(LocalTextFileSystem(), tmp_path).cursor == "c"


def test_recording_a_known_group_refreshes_it_instead_of_duplicating() -> None:
    later = datetime(2026, 2, 1, tzinfo=UTC)
    state = record_group(StateFile(), GroupRecording(fingerprint="abc", seen_at=SEEN_AT))
    state = record_group(state, GroupRecording(fingerprint="abc", seen_at=later))
    assert len(state.seen_groups) == 1
    assert state.seen_groups[0].first_seen_at == SEEN_AT
    assert state.seen_groups[0].last_seen_at == later


def test_seen_group_lookup_matches_only_recorded_fingerprints() -> None:
    state = record_group(StateFile(), GroupRecording(fingerprint="abc", seen_at=SEEN_AT))
    assert has_seen_group_unchanged(state, "abc")
    assert not has_seen_group_unchanged(state, "other")
