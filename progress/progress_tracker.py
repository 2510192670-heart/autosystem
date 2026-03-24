"""Progress tracking for long-running agent sessions."""
import os
from datetime import datetime
from pathlib import Path
from typing import Optional


class ProgressTracker:
    """Tracks progress across agent sessions."""

    def __init__(self, progress_file: str | Path = "claude-progress.txt"):
        self.progress_file = Path(progress_file)
        self.entries: list[dict] = []
        self.load()

    def load(self) -> None:
        """Load progress from file."""
        if self.progress_file.exists():
            try:
                with open(self.progress_file, "r", encoding="utf-8") as f:
                    content = f.read()
                self._parse_progress(content)
            except Exception as e:
                print(f"Error loading progress: {e}")
                self.entries = []
        else:
            self.entries = []

    def _parse_progress(self, content: str) -> None:
        """Parse progress file content into entries."""
        self.entries = []
        current_entry = None

        for line in content.split("\n"):
            line = line.strip()
            if not line:
                continue

            # Look for timestamp markers
            if line.startswith("[") and "]" in line:
                if current_entry:
                    self.entries.append(current_entry)

                # Parse timestamp
                timestamp_end = line.index("]")
                timestamp_str = line[1:timestamp_end]
                message = line[timestamp_end + 1:].strip()

                current_entry = {
                    "timestamp": timestamp_str,
                    "message": message,
                    "details": [],
                }
            elif current_entry and line.startswith("- "):
                current_entry["details"].append(line[2:])
            elif current_entry:
                current_entry["details"].append(line)

        if current_entry:
            self.entries.append(current_entry)

    def save(self) -> None:
        """Save progress to file."""
        self.progress_file.parent.mkdir(parents=True, exist_ok=True)

        lines = []
        lines.append("# Claude Agent Progress Log")
        lines.append(f"# Last updated: {datetime.now().isoformat()}")
        lines.append("")

        for entry in self.entries:
            lines.append(f"[{entry['timestamp']}] {entry['message']}")
            for detail in entry.get("details", []):
                lines.append(f"  - {detail}")
            lines.append("")

        with open(self.progress_file, "w", encoding="utf-8") as f:
            f.write("\n".join(lines))

    def add_entry(
        self,
        message: str,
        details: Optional[list[str]] = None,
        timestamp: Optional[str] = None,
    ) -> None:
        """Add a new progress entry."""
        entry = {
            "timestamp": timestamp or datetime.now().isoformat(),
            "message": message,
            "details": details or [],
        }
        self.entries.append(entry)
        self.save()

    def log_session_start(self, agent_type: str, feature_id: Optional[str] = None) -> None:
        """Log the start of an agent session."""
        details = [f"Agent type: {agent_type}"]
        if feature_id:
            details.append(f"Working on feature: {feature_id}")
        self.add_entry("Session started", details)

    def log_session_end(self, summary: str, changes: Optional[list[str]] = None) -> None:
        """Log the end of an agent session."""
        details = [summary]
        if changes:
            details.extend([f"Change: {c}" for c in changes])
        self.add_entry("Session ended", details)

    def log_feature_start(self, feature_id: str, description: str) -> None:
        """Log the start of feature implementation."""
        self.add_entry(
            f"Started feature: {feature_id}",
            [f"Description: {description}"],
        )

    def log_feature_complete(
        self,
        feature_id: str,
        test_passed: bool,
        notes: Optional[str] = None,
    ) -> None:
        """Log feature completion."""
        details = [f"Test passed: {test_passed}"]
        if notes:
            details.append(f"Notes: {notes}")
        self.add_entry(f"Completed feature: {feature_id}", details)

    def log_git_commit(self, commit_hash: str, message: str) -> None:
        """Log a git commit."""
        self.add_entry(
            f"Git commit: {commit_hash[:8]}",
            [f"Message: {message}"],
        )

    def log_error(self, error_type: str, error_message: str) -> None:
        """Log an error."""
        self.add_entry(
            f"Error: {error_type}",
            [error_message],
        )

    def get_last_session(self) -> Optional[dict]:
        """Get the last session entry."""
        for entry in reversed(self.entries):
            if "Session" in entry.get("message", ""):
                return entry
        return None

    def get_recent_entries(self, n: int = 10) -> list[dict]:
        """Get the n most recent entries."""
        return self.entries[-n:]

    def get_summary(self) -> str:
        """Get a summary of recent progress."""
        if not self.entries:
            return "No progress entries found."

        recent = self.get_recent_entries(5)
        lines = ["Recent Progress:"]
        for entry in recent:
            lines.append(f"  [{entry['timestamp']}] {entry['message']}")

        return "\n".join(lines)


def get_git_info() -> dict:
    """Get current git repository information."""
    info = {
        "branch": "",
        "last_commit": "",
        "status": "",
    }

    try:
        # Get branch
        result = os.popen("git branch --show-current 2>/dev/null").read().strip()
        info["branch"] = result or "unknown"

        # Get last commit
        result = os.popen("git log -1 --oneline 2>/dev/null").read().strip()
        info["last_commit"] = result or "no commits"

        # Get status
        result = os.popen("git status --short 2>/dev/null").read().strip()
        if result:
            info["status"] = "dirty"
        else:
            info["status"] = "clean"
    except Exception:
        pass

    return info
