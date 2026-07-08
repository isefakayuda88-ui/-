from pathlib import Path

REQUIRED_PATHS = (
    "apps/game",
    "apps/admin",
    "services/api",
    "services/worker",
    "packages/contracts",
    "packages/rule-fixtures",
    "README.md",
    ".editorconfig",
    "eslint.config.js",
    "pyproject.toml",
    "vitest.config.ts",
)


def test_task_1_1_scaffold_paths_exist() -> None:
    root = Path(__file__).resolve().parents[1]

    for relative_path in REQUIRED_PATHS:
        assert (root / relative_path).exists(), f"missing scaffold path: {relative_path}"
