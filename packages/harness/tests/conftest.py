from collections.abc import Callable
from pathlib import Path

import pytest

WriteRepository = Callable[[dict[str, str]], Path]

HEALTHY_REPOSITORY_FILES = {
    "AGENTS.md": (
        "# Rules\n\nKeep changes small.\n\nVerify with `bun run check`.\n\n"
        "Read .antibody/memory.md first.\n"
    ),
    "CLAUDE.md": "@AGENTS.md\n",
    ".claude/skills/review/SKILL.md": "# Review\n",
    ".claude/settings.json": "{}",
    ".antibody/memory.md": "# Memory\n",
    ".env.example": "TOKEN=\n",
    ".coderabbit.yaml": "reviews: {}\n",
    "eslint.config.js": "export default [];\n",
    ".prettierrc": "{}",
    "sgconfig.yml": "ruleDirs:\n  - rules\n",
    ".dependency-cruiser.js": "module.exports = {};\n",
    "tsconfig.json": '{\n  // strict on\n  "compilerOptions": {"strict": true,},\n}\n',
    "package.json": (
        '{"scripts": {"check": "bun run lint"},'
        ' "devDependencies": {"eslint": "9.0.0", "prettier": "3.0.0",'
        ' "typescript": "5.0.0", "vitest": "3.0.0"}}'
    ),
    "pyproject.toml": (
        '[tool.pyright]\ntypeCheckingMode = "strict"\n\n[tool.importlinter]\nroot_package = "x"\n'
    ),
    "lefthook.yml": "pre-commit:\n  commands:\n    lint:\n      run: bun run lint\n",
    ".github/workflows/ci.yml": "jobs:\n  check:\n    steps:\n      - run: bun run check\n",
}


@pytest.fixture
def write_repository(tmp_path: Path) -> WriteRepository:
    def write(files: dict[str, str]) -> Path:
        root = tmp_path / "repository"
        root.mkdir(exist_ok=True)

        for relative_path, text in files.items():
            path = root / relative_path
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text)

        return root

    return write


@pytest.fixture
def healthy_repository(write_repository: WriteRepository) -> Path:
    return write_repository(HEALTHY_REPOSITORY_FILES)


@pytest.fixture
def bare_repository(write_repository: WriteRepository) -> Path:
    return write_repository({"README.md": "# Project\n", "src/main.py": "x = 1\n"})
