#!/usr/bin/env python3
"""Coding Agent - Implements features incrementally.

This agent runs in subsequent sessions to implement features one at a time.
It reads progress, picks the next feature, implements it, tests, commits,
and updates progress.
"""
import asyncio
import os
import subprocess
import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from agents import Agent, ModelConfig
from agents.tools import FileReadTool, FileWriteTool, ThinkTool
from progress import FeatureManager, Feature, FeatureStatus, ProgressTracker


CODING_AGENT_SYSTEM_PROMPT = """You are the Coding Agent, responsible for implementing features incrementally.

## Your Workflow
1. Read progress file (claude-progress.txt) to understand what was done
2. Read feature list (feature_list.json) to see what's pending
3. Check git log to see recent commits
4. Select the next pending feature (highest priority, dependencies satisfied)
5. Implement the feature completely
6. Write or update tests
7. Run tests to verify the implementation
8. Commit changes with descriptive message
9. Update feature_list.json (mark feature as completed if tests pass)
10. Update claude-progress.txt with what was done

## Important Rules
- Only work on ONE feature per session
- Always run tests before marking a feature complete
- Make atomic commits (one feature per commit)
- Keep the codebase in a clean, working state after each session
- Document any issues or blockers in the progress file

## Test Requirements
- Each feature must have corresponding tests
- Tests must pass before marking feature complete
- Use appropriate testing framework for the project

## Commit Format
Use conventional commit format:
- feat: add new feature
- fix: fix a bug
- refactor: code refactoring
- test: add or update tests
- docs: documentation changes
"""


async def run_coding_agent(
    project_path: str = ".",
    feature_id: str | None = None,
    verbose: bool = True,
) -> None:
    """Run the Coding Agent to implement the next feature.

    Args:
        project_path: Path to the project
        feature_id: Specific feature ID to work on (optional, auto-selects if not provided)
        verbose: Enable verbose output
    """
    # Change to project directory
    os.chdir(project_path)

    # Load progress
    progress = ProgressTracker("claude-progress.txt")
    feature_manager = FeatureManager("feature_list.json")

    # Get git info
    try:
        git_log = subprocess.check_output(
            ["git", "log", "--oneline", "-10"],
            stderr=subprocess.DEVNULL
        ).decode().strip()
    except subprocess.CalledProcessError:
        git_log = "No git history or not a git repository"

    # Determine which feature to work on
    if feature_id:
        feature = feature_manager.get_feature(feature_id)
        if not feature:
            print(f"Error: Feature {feature_id} not found")
            return
    else:
        # Check for in-progress feature first
        feature = feature_manager.get_in_progress()
        if not feature:
            # Get next pending feature
            feature = feature_manager.get_next_pending()

    if not feature:
        print("No pending features to work on!")
        print(feature_manager.get_summary())
        return

    # Mark feature as in progress
    feature_manager.mark_in_progress(feature.id)

    # Create agent
    agent = Agent(
        name="CodingAgent",
        system=CODING_AGENT_SYSTEM_PROMPT,
        tools=[
            FileReadTool(),
            FileWriteTool(),
            ThinkTool(),
        ],
        config=ModelConfig(
            model="claude-sonnet-4-20250514",
            max_tokens=8192,
        ),
        verbose=verbose,
    )

    # Prepare context for agent
    recent_progress = progress.get_summary()
    feature_summary = feature_manager.get_summary()

    user_input = f"""
## Current Session Context

### Recent Progress
{recent_progress}

### Feature Status
{feature_summary}

### Git History (last 10 commits)
```
{git_log}
```

### Current Feature to Implement
ID: {feature.id}
Category: {feature.category}
Description: {feature.description}
Priority: {feature.priority}
Steps:
{chr(10).join(f'  - {s.description}' for s in feature.steps)}
Test Command: {feature.test_command or 'Not specified'}
Dependencies: {', '.join(feature.dependencies) if feature.dependencies else 'None'}

Please implement this feature completely, run tests, and commit the changes.
Update feature_list.json and claude-progress.txt after completion.
"""

    # Log session start
    progress.log_session_start("CodingAgent", feature.id)

    print("=" * 60)
    print(f"CODING AGENT STARTING")
    print(f"Working on: {feature.id} - {feature.description}")
    print("=" * 60)

    # Run agent
    response = await agent.run_async(user_input)

    print("\n" + "=" * 60)
    print("CODING AGENT COMPLETE")
    print("=" * 60)

    # Print updated status
    feature_manager.load()
    print("\n" + feature_manager.get_summary())

    return response


def main():
    """Main entry point."""
    import argparse

    parser = argparse.ArgumentParser(
        description="Run the Coding Agent to implement the next feature"
    )
    parser.add_argument(
        "--path",
        default=".",
        help="Path to the project (default: current directory)",
    )
    parser.add_argument(
        "--feature",
        help="Specific feature ID to work on (auto-selects if not provided)",
    )
    parser.add_argument(
        "--quiet",
        action="store_true",
        help="Disable verbose output",
    )

    args = parser.parse_args()

    asyncio.run(run_coding_agent(
        project_path=args.path,
        feature_id=args.feature,
        verbose=not args.quiet,
    ))


if __name__ == "__main__":
    main()
