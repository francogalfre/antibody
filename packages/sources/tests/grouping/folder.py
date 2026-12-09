from antibody.sources.grouping.folder import is_same_folder


def test_files_in_one_folder_match() -> None:
    assert is_same_folder("src/api/a.ts", "src/api/b.ts")


def test_files_in_different_folders_do_not_match() -> None:
    assert not is_same_folder("src/api/a.ts", "src/web/a.ts")


def test_a_missing_path_never_matches() -> None:
    assert not is_same_folder(None, None)
