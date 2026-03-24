# Feature List JSON Schema

## Schema Definition

```json
{
  "$schema": "http://json-schema.org/draft-07/schema#",
  "title": "FeatureList",
  "type": "object",
  "required": ["project_name", "created", "features"],
  "properties": {
    "project_name": {
      "type": "string",
      "description": "Unique project identifier"
    },
    "created": {
      "type": "string",
      "format": "date-time",
      "description": "ISO 8601 timestamp of creation"
    },
    "updated": {
      "type": "string",
      "format": "date-time",
      "description": "Last modification timestamp"
    },
    "features": {
      "type": "array",
      "items": {
        "$ref": "#/definitions/Feature"
      }
    },
    "metadata": {
      "type": "object",
      "properties": {
        "tech_stack": {
          "type": "array",
          "items": {"type": "string"}
        },
        "estimated_sessions": {
          "type": "integer"
        }
      }
    }
  },
  "definitions": {
    "Feature": {
      "type": "object",
      "required": ["id", "category", "description", "steps", "status"],
      "properties": {
        "id": {
          "type": "string",
          "pattern": "^[a-z0-9-]+$",
          "description": "Kebab-case unique identifier"
        },
        "category": {
          "type": "string",
          "enum": ["core", "ui", "api", "testing", "docs", "infra", "security"],
          "description": "Feature category for grouping"
        },
        "description": {
          "type": "string",
          "maxLength": 200,
          "description": "Human-readable feature description"
        },
        "steps": {
          "type": "array",
          "items": {"type": "string"},
          "minItems": 1,
          "description": "Ordered implementation steps"
        },
        "status": {
          "type": "string",
          "enum": ["pending", "in_progress", "completed", "blocked", "skipped"],
          "default": "pending"
        },
        "passes": {
          "type": "integer",
          "minimum": 0,
          "default": 0,
          "description": "Number of implementation passes"
        },
        "dependencies": {
          "type": "array",
          "items": {"type": "string"},
          "description": "IDs of features that must complete first"
        },
        "notes": {
          "type": "string",
          "description": "Implementation notes or blocker details"
        },
        "estimated_lines": {
          "type": "integer",
          "minimum": 1,
          "description": "Estimated lines of code"
        },
        "files_modified": {
          "type": "array",
          "items": {"type": "string"},
          "description": "Files touched during implementation"
        }
      }
    }
  }
}
```

## Category Definitions

| Category | Description | Example Features |
|----------|-------------|------------------|
| `core` | Core business logic | data-models, business-rules |
| `ui` | User interface components | dashboard, forms, navigation |
| `api` | API endpoints and routes | rest-endpoints, graphql-resolvers |
| `testing` | Test coverage | unit-tests, integration-tests |
| `docs` | Documentation | readme, api-docs |
| `infra` | Infrastructure | docker, ci-cd, deployment |
| `security` | Security features | auth, encryption, validation |

## Status Transitions

```
pending ──→ in_progress ──→ completed
    │            │              │
    │            ↓              │
    │        blocked ───────────┘
    │            │
    ↓            ↓
skipped ←───────┘
```

### Status Semantics

- **pending**: Not started, ready to be picked up
- **in_progress**: Currently being worked on
- **completed**: Fully implemented and tested
- **blocked**: Cannot proceed due to dependency or issue
- **skipped**: Deferred or deemed unnecessary

## Example Valid Feature List

```json
{
  "project_name": "task-manager",
  "created": "2024-01-15T10:30:00Z",
  "updated": "2024-01-16T14:20:00Z",
  "metadata": {
    "tech_stack": ["python", "fastapi", "sqlalchemy", "pytest"],
    "estimated_sessions": 8
  },
  "features": [
    {
      "id": "data-models",
      "category": "core",
      "description": "Define SQLAlchemy models for Task and User entities",
      "steps": [
        "Create models/task.py with Task class",
        "Create models/user.py with User class",
        "Add relationships between models",
        "Create database migration"
      ],
      "status": "completed",
      "passes": 1,
      "dependencies": [],
      "estimated_lines": 80,
      "files_modified": ["models/task.py", "models/user.py"]
    },
    {
      "id": "auth-system",
      "category": "security",
      "description": "Implement JWT-based authentication",
      "steps": [
        "Add passlib and python-jose dependencies",
        "Create auth/service.py with token generation",
        "Create auth/routes.py with login endpoint",
        "Add password hashing utilities",
        "Write auth tests"
      ],
      "status": "in_progress",
      "passes": 0,
      "dependencies": ["data-models"],
      "notes": "Currently implementing token generation"
    },
    {
      "id": "task-crud",
      "category": "api",
      "description": "Implement CRUD endpoints for tasks",
      "steps": [
        "Create routes/tasks.py",
        "Implement GET /tasks (list with pagination)",
        "Implement POST /tasks (create)",
        "Implement PUT /tasks/{id} (update)",
        "Implement DELETE /tasks/{id} (delete)",
        "Add request validation with Pydantic",
        "Write endpoint tests"
      ],
      "status": "pending",
      "passes": 0,
      "dependencies": ["data-models", "auth-system"],
      "estimated_lines": 150
    }
  ]
}
```

## Validation Rules

1. All feature IDs must be unique within a project
2. Dependencies must reference existing feature IDs
3. No circular dependencies allowed
4. `in_progress` features should have at most one per session
5. `blocked` features must have `notes` explaining the blocker
