#!/usr/bin/env python3
"""Initializer Agent - Sets up project structure and creates feature list.

This is the first agent to run in a long-running agent session.
It creates the project skeleton and initializes the feature list.
"""
import asyncio
import os
import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from agents import Agent, ModelConfig
from agents.tools import FileReadTool, FileWriteTool, ThinkTool
from progress import FeatureManager, Feature, FeatureStatus


INITIALIZER_SYSTEM_PROMPT = """You are the Initializer Agent, responsible for setting up new projects.

Your responsibilities:
1. Create the initial project structure (directories, basic files)
2. Initialize git repository if not already done
3. Create the feature_list.json with all planned features
4. Make the first commit with the initial project setup

## Feature List Format
Create a feature_list.json in the project root with this structure:
```json
{
  "version": "1.0",
  "features": [
    {
      "id": "FEAT-001",
      "category": "core",
      "description": "Description of the feature",
      "steps": [
        {"description": "Step 1", "completed": false, "notes": ""},
        {"description": "Step 2", "completed": false, "notes": ""}
      ],
      "status": "pending",
      "priority": 5,
      "dependencies": [],
      "test_command": "pytest tests/test_feature.py",
      "test_passed": false,
      "notes": ""
    }
  ]
}
```

## Important Rules
- Each feature should be completable in a single session
- Features should be atomic and testable
- Mark dependencies between features clearly
- Include test commands for each feature
- Create a progress file (claude-progress.txt) for tracking

After setup, provide a summary of what was created and the features to be implemented.
"""


async def run_initializer(
    project_description: str,
    project_path: str = ".",
    verbose: bool = True,
) -> None:
    """Run the Initializer Agent to set up a new project.

    Args:
        project_description: Description of the project to create
        project_path: Path where the project should be created
        verbose: Enable verbose output
    """
    # Change to project directory
    os.chdir(project_path)

    # Initialize feature manager
    feature_manager = FeatureManager("feature_list.json")

    # Create agent
    agent = Agent(
        name="InitializerAgent",
        system=INITIALIZER_SYSTEM_PROMPT,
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

    # Prepare input for agent
    user_input = f"""
Please initialize a new project with the following description:

{project_description}

Tasks:
1. Create project directory structure
2. Initialize git repository (if not already done)
3. Create feature_list.json with planned features
4. Create claude-progress.txt for progress tracking
5. Make initial commit with message "Initial project setup"

Please break down the project into atomic, testable features that can each be completed in a single session.
"""

    # Run agent
    print("=" * 60)
    print("INITIALIZER AGENT STARTING")
    print("=" * 60)

    response = await agent.run_async(user_input)

    print("\n" + "=" * 60)
    print("INITIALIZER AGENT COMPLETE")
    print("=" * 60)

    # Print feature summary
    feature_manager.load()
    print("\n" + feature_manager.get_summary())

    return response


def main():
    """Main entry point."""
    import argparse

    parser = argparse.ArgumentParser(
        description="Run the Initializer Agent to set up a new project"
    )
    parser.add_argument(
        "description",
        help="Description of the project to create",
    )
    parser.add_argument(
        "--path",
        default=".",
        help="Path where the project should be created (default: current directory)",
    )
    parser.add_argument(
        "--quiet",
        action="store_true",
        help="Disable verbose output",
    )

    args = parser.parse_args()

    asyncio.run(run_initializer(
        project_description=args.description,
        project_path=args.path,
        verbose=not args.quiet,
    ))


if __name__ == "__main__":
    main()
