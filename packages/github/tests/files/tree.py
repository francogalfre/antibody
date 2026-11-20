from antibody.github.files.read import read_repository_file
from antibody.github.files.tree import list_default_branch_paths
from antibody.github.testing.fake import FakeFileTransport


async def test_tree_is_read_from_the_default_branch() -> None:
    transport = FakeFileTransport(["AGENTS.md", "src/app.py"], {})

    paths = await list_default_branch_paths(transport, "acme/widgets")

    assert paths == ("AGENTS.md", "src/app.py")
    assert transport.operations == [
        "read_default_branch_name:acme/widgets",
        "read_tree_paths:acme/widgets:trunk",
    ]


async def test_file_text_is_read_by_path() -> None:
    transport = FakeFileTransport([], {"AGENTS.md": "Use uv."})

    assert await read_repository_file(transport, "acme/widgets", "AGENTS.md") == "Use uv."
    assert await read_repository_file(transport, "acme/widgets", "missing.md") is None
