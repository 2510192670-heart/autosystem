# Long-Running Agent Workflow Documentation

## Complete Session Workflow

### Phase 1: Project Initialization (First Session)

#### 1.1 Requirement Analysis

The Initializer Agent should:

1. Parse user requirements into atomic features
2. Identify technology stack and dependencies
3. Create logical feature ordering based on dependencies
4. Estimate complexity for each feature

#### 1.2 Skeleton Creation

Generate minimal working project:

```
project/
├── src/
│   └── __init__.py
├── tests/
│   └── __init__.py
├── requirements.txt
├── pyproject.toml
└── README.md
```

#### 1.3 Feature List Generation

Create `feature_list.json` with all identified features:

```json
{
  "project_name": "task-manager",
  "created": "2024-01-15T10:30:00Z",
  "features": [
    {
      "id": "core-data-models",
      "category": "core",
      "description": "Define core data models for tasks",
      "steps": [
        "Create Task model with id, title, description, status",
        "Create User model with id, name, email",
        "Add model validation",
        "Write unit tests for models"
      ],
      "status": "pending",
      "passes": 0,
      "dependencies": []
    }
  ]
}
```

### Phase 2: Development Sessions

#### 2.1 Session Start Protocol

```python
def session_start():
    # 1. Read progress
    progress = read_file("claude-progress.txt")
    
    # 2. Load feature list
    features = load_json("feature_list.json")
    
    # 3. Find next feature
    next_feature = find_next_incomplete(features)
    
    # 4. Set working context
    set_context(next_feature)
```

#### 2.2 Feature Implementation Cycle

```
┌──────────────────────────────────────────────┐
│           FEATURE IMPLEMENTATION              │
├──────────────────────────────────────────────┤
│  1. Mark feature as "in_progress"            │
│  2. Implement step by step                   │
│  3. Write tests for new code                 │
│  4. Run all tests                            │
│  5. If tests pass:                           │
│     - Mark feature as "completed"            │
│     - Increment passes                       │
│  6. If tests fail:                           │
│     - Debug and fix                          │
│     - Re-run tests                           │
│  7. Commit changes                           │
└──────────────────────────────────────────────┘
```

#### 2.3 Session End Protocol

```python
def session_end():
    # 1. Commit all changes
    git_commit(f"feat: complete {current_feature['id']}")
    
    # 2. Update feature list
    update_feature_status(feature_id, status)
    
    # 3. Write progress log
    append_progress("""
## Session: {timestamp}

### Completed
- [x] Feature: {feature_id}
  - {implementation_notes}

### Next
- {next_feature_description}
""")
    
    # 4. Final commit
    git_commit("docs: update progress")
```

## Feature Dependency Management

### Dependency Graph

```
     user-auth
        │
        ├──→ session-management
        │         │
        │         └──→ protected-routes
        │
        └──→ user-profile

     data-models
        │
        └──→ crud-operations
                  │
                  └──→ api-endpoints
```

### Resolution Order

1. Start with features having no dependencies
2. Complete dependencies before dependents
3. For circular dependencies, break into smaller features

## Error Recovery Strategies

### When a Feature Fails

1. **Mark as blocked** with detailed notes
2. **Create debug feature** to investigate
3. **Continue with independent features**
4. **Return to blocked feature** when resolved

### When Context is Lost

1. Read `claude-progress.txt` for history
2. Load `feature_list.json` for current state
3. Check git history for recent changes
4. Resume from last known good state

## Multi-Pass Development

Some features require multiple passes:

```json
{
  "id": "api-optimization",
  "passes": 2,
  "pass_history": [
    {
      "pass": 1,
      "date": "2024-01-15",
      "changes": "Basic implementation",
      "status": "needs_refinement"
    },
    {
      "pass": 2,
      "date": "2024-01-16", 
      "changes": "Added caching and pagination",
      "status": "completed"
    }
  ]
}
```

## Git Integration

### Commit Message Format

```
feat: implement {feature-id}

- {change_1}
- {change_2}

Refs: #{feature-number}
```

### Branch Strategy

```
main
  │
  ├── feature/core-data-models
  ├── feature/user-auth
  └── feature/api-endpoints
```

Each feature gets its own branch, merged after tests pass.
