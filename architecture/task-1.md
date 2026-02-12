# Task 1: Project Setup

## System Overview

This task establishes the foundational project structure for LibreWatch, a real-time manufacturing line monitoring dashboard. It creates the directory hierarchy, initializes Python packages with `__init__.py` files, and defines dependencies in `requirements.txt`. This setup enables all subsequent tasks to import modules correctly and ensures consistent dependency management across the development team.

## Files to Implement

### requirements.txt

**Responsibilities:**
- Define all Python package dependencies with pinned versions
- Include production dependencies (FastAPI, SQLAlchemy, etc.)
- Include development dependencies (pytest, httpx)

**Public Interface:**
```
# No code interface - this is a dependency manifest
# Dependencies listed here will be installed via: pip install -r requirements.txt
```

**Dependencies:**
- None (this is the root dependency file)

**Example Usage:**
```bash
pip install -r requirements.txt
```

### app/__init__.py

**Responsibilities:**
- Initialize the app package
- Export key modules for convenient imports

**Public Interface:**
```python
# Package marker - enables "from app import ..." syntax
__version__: str = "0.1.0"
```

**Dependencies:**
- None

**Example Usage:**
```python
from app import __version__
print(__version__)  # "0.1.0"
```

### app/routes/__init__.py

**Responsibilities:**
- Initialize the routes subpackage
- Export router objects for main.py to include

**Public Interface:**
```python
# Package marker for routes module
# Routers will be exported here after Tasks 5 and 6 implement them
```

**Dependencies:**
- None

**Example Usage:**
```python
from app.routes import api_router, websocket_router
```

### tests/__init__.py

**Responsibilities:**
- Initialize the tests package for pytest discovery

**Public Interface:**
```python
# Package marker for tests
```

**Dependencies:**
- None

## Dependency Contracts (Read-Only)

This task has no external dependencies - it is the foundation for all other tasks.

## Test Expectations

Tests should verify:
- `requirements.txt` exists and contains expected packages (fastapi, sqlalchemy, pytest, etc.)
- All `__init__.py` files exist and are importable
- The `app` package can be imported without errors
- The `app.routes` subpackage can be imported without errors
- `__version__` is accessible from the app package
