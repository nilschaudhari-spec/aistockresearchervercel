"""Top-level repository structural and configuration sanity tests."""

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def test_required_root_files_and_directories_exist() -> None:
    expected = [
        "README.md",
        "LICENSE",
        ".gitignore",
        ".editorconfig",
        ".env.example",
        "docker-compose.yml",
        "docker-compose.dev.yml",
        "docker-compose.prod.yml",
        "project_state.md",
        "task_tracker.md",
        "pending_tasks.md",
        "implementation_log.md",
        "architecture_decisions.md",
        "known_issues.md",
        "testing_status.md",
        "release_checklist.md",
        "backend",
        "frontend",
        "android",
        "docs",
        "infrastructure",
        "scripts",
    ]
    for item in expected:
        assert (ROOT / item).exists(), f"Missing {item}"
