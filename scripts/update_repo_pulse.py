"""Update the Repository Pulse section of README.md with live git stats.

Replaces the block between <!-- REPO_PULSE_START --> and
<!-- REPO_PULSE_END --> with current repository metrics. Safe to run
locally and inside GitHub Actions.
"""

from datetime import datetime, timezone
from pathlib import Path
import subprocess

README_PATH = Path(__file__).resolve().parents[1] / "README.md"
START_MARKER = "<!-- REPO_PULSE_START -->"
END_MARKER = "<!-- REPO_PULSE_END -->"


def git(*args: str) -> str:
    """Run a git command and return its stripped stdout, or '-' on failure."""
    try:
        result = subprocess.run(
            ["git", *args],
            capture_output=True,
            text=True,
            check=True,
            cwd=README_PATH.parent,
        )
        return result.stdout.strip() or "-"
    except (subprocess.CalledProcessError, FileNotFoundError):
        return "-"


def build_block() -> str:
    branch = git("branch", "--show-current")
    last_commit = git("log", "-1", "--format=%cd", "--date=short")
    total_commits = git("rev-list", "--count", "HEAD")
    files_tracked = str(len(git("ls-files").splitlines())) if git("ls-files") != "-" else "-"
    last_updated = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

    return (
        f"- **Branch:** {branch}\n"
        f"- **Last commit:** {last_commit}\n"
        f"- **Total commits:** {total_commits}\n"
        f"- **Files tracked:** {files_tracked}\n"
        f"- **Last updated:** {last_updated}\n"
    )


def update_readme(readme_path: Path) -> None:
    content = readme_path.read_text(encoding="utf-8")
    new_block = build_block()

    if START_MARKER in content and END_MARKER in content:
        before, _, after = content.partition(START_MARKER)
        _, _, rest = after.partition(END_MARKER)
        updated = before + START_MARKER + "\n" + new_block + END_MARKER + rest
    else:
        updated = content.rstrip() + "\n\n" + START_MARKER + "\n" + new_block + END_MARKER + "\n"

    readme_path.write_text(updated, encoding="utf-8")
    print("Updated README Repository Pulse section.")


if __name__ == "__main__":
    update_readme(README_PATH)
