"""Feature list management for long-running agents."""
import json
from dataclasses import dataclass, field, asdict
from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import Any, Optional


class FeatureStatus(Enum):
    """Status of a feature in the development cycle."""
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"
    SKIPPED = "skipped"


@dataclass
class FeatureStep:
    """A single step in a feature implementation."""
    description: str
    completed: bool = False
    notes: str = ""


@dataclass
class Feature:
    """A feature to be implemented by the agent."""
    id: str
    category: str
    description: str
    steps: list[FeatureStep] = field(default_factory=list)
    status: FeatureStatus = FeatureStatus.PENDING
    priority: int = 5  # 1-10, higher is more important
    dependencies: list[str] = field(default_factory=list)  # Feature IDs
    created_at: str = ""
    updated_at: str = ""
    test_command: str = ""
    test_passed: bool = False
    notes: str = ""

    def __post_init__(self):
        if not self.created_at:
            self.created_at = datetime.now().isoformat()
        if not self.updated_at:
            self.updated_at = self.created_at

    def to_dict(self) -> dict[str, Any]:
        """Convert feature to dictionary for JSON serialization."""
        return {
            "id": self.id,
            "category": self.category,
            "description": self.description,
            "steps": [{"description": s.description, "completed": s.completed, "notes": s.notes} for s in self.steps],
            "status": self.status.value,
            "priority": self.priority,
            "dependencies": self.dependencies,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
            "test_command": self.test_command,
            "test_passed": self.test_passed,
            "notes": self.notes,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Feature":
        """Create feature from dictionary."""
        steps = [FeatureStep(**s) for s in data.get("steps", [])]
        return cls(
            id=data["id"],
            category=data["category"],
            description=data["description"],
            steps=steps,
            status=FeatureStatus(data.get("status", "pending")),
            priority=data.get("priority", 5),
            dependencies=data.get("dependencies", []),
            created_at=data.get("created_at", ""),
            updated_at=data.get("updated_at", ""),
            test_command=data.get("test_command", ""),
            test_passed=data.get("test_passed", False),
            notes=data.get("notes", ""),
        )


class FeatureManager:
    """Manages the feature list for long-running agent sessions."""

    def __init__(self, feature_file: str | Path = "feature_list.json"):
        self.feature_file = Path(feature_file)
        self.features: list[Feature] = []
        self.load()

    def load(self) -> None:
        """Load features from JSON file."""
        if self.feature_file.exists():
            try:
                with open(self.feature_file, "r", encoding="utf-8") as f:
                    data = json.load(f)
                self.features = [Feature.from_dict(item) for item in data.get("features", [])]
            except Exception as e:
                print(f"Error loading feature list: {e}")
                self.features = []
        else:
            self.features = []

    def save(self) -> None:
        """Save features to JSON file."""
        self.feature_file.parent.mkdir(parents=True, exist_ok=True)
        data = {
            "version": "1.0",
            "updated_at": datetime.now().isoformat(),
            "features": [f.to_dict() for f in self.features],
        }
        with open(self.feature_file, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

    def add_feature(self, feature: Feature) -> None:
        """Add a new feature to the list."""
        self.features.append(feature)
        self.save()

    def get_feature(self, feature_id: str) -> Optional[Feature]:
        """Get a feature by ID."""
        for f in self.features:
            if f.id == feature_id:
                return f
        return None

    def update_feature(self, feature: Feature) -> None:
        """Update an existing feature."""
        for i, f in enumerate(self.features):
            if f.id == feature.id:
                feature.updated_at = datetime.now().isoformat()
                self.features[i] = feature
                self.save()
                return

    def get_next_pending(self) -> Optional[Feature]:
        """Get the next pending feature to work on.

        Selection criteria:
        1. Status is PENDING
        2. All dependencies are completed
        3. Highest priority first
        """
        pending = [f for f in self.features if f.status == FeatureStatus.PENDING]

        # Filter by dependencies
        eligible = []
        for f in pending:
            deps_complete = all(
                self.get_feature(dep_id)?.status == FeatureStatus.COMPLETED
                for dep_id in f.dependencies
            )
            if deps_complete:
                eligible.append(f)

        if not eligible:
            return None

        # Sort by priority (descending)
        eligible.sort(key=lambda x: x.priority, reverse=True)
        return eligible[0]

    def get_in_progress(self) -> Optional[Feature]:
        """Get the currently in-progress feature."""
        for f in self.features:
            if f.status == FeatureStatus.IN_PROGRESS:
                return f
        return None

    def mark_in_progress(self, feature_id: str) -> None:
        """Mark a feature as in progress."""
        feature = self.get_feature(feature_id)
        if feature:
            feature.status = FeatureStatus.IN_PROGRESS
            feature.updated_at = datetime.now().isoformat()
            self.save()

    def mark_completed(self, feature_id: str, test_passed: bool = True) -> None:
        """Mark a feature as completed."""
        feature = self.get_feature(feature_id)
        if feature:
            feature.status = FeatureStatus.COMPLETED
            feature.test_passed = test_passed
            feature.updated_at = datetime.now().isoformat()
            self.save()

    def mark_failed(self, feature_id: str, notes: str = "") -> None:
        """Mark a feature as failed."""
        feature = self.get_feature(feature_id)
        if feature:
            feature.status = FeatureStatus.FAILED
            feature.notes = notes
            feature.updated_at = datetime.now().isoformat()
            self.save()

    def get_summary(self) -> str:
        """Get a summary of all features."""
        total = len(self.features)
        completed = sum(1 for f in self.features if f.status == FeatureStatus.COMPLETED)
        in_progress = sum(1 for f in self.features if f.status == FeatureStatus.IN_PROGRESS)
        pending = sum(1 for f in self.features if f.status == FeatureStatus.PENDING)
        failed = sum(1 for f in self.features if f.status == FeatureStatus.FAILED)

        return (
            f"Feature Summary:\n"
            f"  Total: {total}\n"
            f"  ✅ Completed: {completed}\n"
            f"  🔄 In Progress: {in_progress}\n"
            f"  ⏳ Pending: {pending}\n"
            f"  ❌ Failed: {failed}\n"
            f"  Progress: {completed}/{total} ({100*completed//max(total,1)}%)"
        )
