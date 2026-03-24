---
name: long-running-agent
description: This skill should be used when building or working with long-running agent systems that need to maintain progress across session boundaries. Use when the task involves: (1) Creating autonomous coding agents, (2) Implementing progress tracking for multi-session workflows, (3) Managing feature lists and atomic task decomposition, (4) Setting up dual-agent architectures (Initializer + Coding Agent). Triggers: "long-running agent", "autonomous coding", "agent harness", "multi-session development", "progress tracking for agents".
---

# Long Running Agent Harness

## Overview

This skill provides a complete framework for building long-running agent systems based on Anthropic's engineering blog "Effective Harnesses for Long-Running Agents". The core problem it solves: when an agent's context window resets between sessions, it loses all memory of previous work—like a new engineer joining a project mid-stream. The solution is a dual-agent architecture with persistent progress tracking.

## Core Architecture

### Dual-Agent Pattern

```
┌─────────────────────────────────────────────────────────────┐
│                    FIRST SESSION                            │
│  ┌─────────────────┐                                        │
│  │ Initializer     │ → Analyze requirements                 │
│  │ Agent           │ → Create project skeleton              │
│  │                 │ → Generate feature_list.json           │
│  │                 │ → Write claude-progress.txt            │
│  └─────────────────┘                                        │
└─────────────────────────────────────────────────────────────┘
                           ↓
┌─────────────────────────────────────────────────────────────┐
│                 SUBSEQUENT SESSIONS                         │
│  ┌─────────────────┐                                        │
│  │ Coding Agent    │ → Read claude-progress.txt             │
│  │                 │ → Pick next incomplete feature         │
│  │                 │ → Implement ONE feature                │
│  │                 │ → Run tests                            │
│  │                 │ → Git commit                           │
│  │                 │ → Update progress                      │
│  └─────────────────┘                                        │
│           (Repeat until all features complete)              │
└─────────────────────────────────────────────────────────────┘
```

### Key Files

| File | Purpose |
|------|---------|
| `feature_list.json` | Atomic feature list with status tracking |
| `claude-progress.txt` | Human-readable progress log |
| `config/prompts/` | Agent system prompts |
| `progress/` | Progress management Python modules |

## Workflow Decision Tree

```
START
  │
  ├── Is this a NEW project (no feature_list.json)?
  │   │
  │   └── YES → Run Initializer Agent
  │              1. Analyze requirements from user
  │              2. Create project skeleton
  │              3. Generate feature_list.json
  │              4. Initialize claude-progress.txt
  │              5. Exit with instructions for next session
  │
  └── NO → Run Coding Agent
            1. Read claude-progress.txt
            2. Load feature_list.json
            3. Find next incomplete feature
            4. Implement feature
            5. Run tests (if applicable)
            6. Git commit
            7. Update progress files
            8. Check if more features remain
               ├── YES → Exit, wait for next session
               └── NO → Project complete!
```

## Feature List Structure

Each feature in `feature_list.json` follows this schema:

```json
{
  "id": "unique-identifier",
  "category": "core|ui|api|testing|docs",
  "description": "Human-readable description",
  "steps": [
    "Step 1: Specific implementation action",
    "Step 2: Another action",
    "Step 3: Testing/validation"
  ],
  "status": "pending|in_progress|completed|blocked",
  "passes": 0,
  "notes": "Implementation notes or blockers"
}
```

### Atomic Feature Principles

1. **Single Session**: Each feature must be completable in ONE session
2. **Independent**: Features should not have circular dependencies
3. **Testable**: Each feature has clear completion criteria
4. **Estimated**: ~50-100 lines of code per feature

## Progress Tracking Protocol

### claude-progress.txt Format

```
# Project Progress Log
## Session: 2024-01-15 10:30

### Completed
- [x] Feature: user-auth
  - Implemented JWT authentication
  - Added password hashing
  - Tests passing

### In Progress
- [ ] Feature: dashboard-ui (50%)
  - Basic layout complete
  - Need: chart components

### Next Session
- Continue dashboard-ui
- Then: api-integration
```

### Session End Checklist

Before ending any session:

- [ ] All changes committed to git
- [ ] `feature_list.json` status updated
- [ ] `claude-progress.txt` updated with:
  - What was completed
  - What's in progress
  - What's next
  - Any blockers or notes

## Implementation Guide

### Using the Framework

```bash
# First session - Initialize new project
python scripts/run_initializer.py "Build a task management app"

# Subsequent sessions - Continue development
python scripts/run_coding_agent.py
```

### Agent Core Components

The framework provides:

1. **Agent Base Class** (`agents/agent.py`)
   - Tool execution with parallel support
   - Message history management with token tracking
   - MCP (Model Context Protocol) integration

2. **Tools** (`agents/tools/`)
   - `think.py`: Structured reasoning
   - `file_tools.py`: File read/write
   - `mcp_tool.py`: External tool integration

3. **Progress Management** (`progress/`)
   - `feature_manager.py`: Feature list CRUD
   - `progress_tracker.py`: Progress logging

## References

For detailed implementation details, see:
- `references/workflow.md`: Complete workflow documentation
- `references/feature_list_schema.md`: Feature list JSON schema

## Assets

- `assets/feature_list_template.json`: Template for new projects
- `assets/progress_template.txt`: Template for progress logs
