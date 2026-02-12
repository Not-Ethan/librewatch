"""Pytest configuration and fixtures for LibreWatch tests."""

import pytest
import os
import tempfile

# Use in-memory SQLite for tests
os.environ["LIBREWATCH_DATABASE_URL"] = "sqlite:///:memory:"


@pytest.fixture(scope="session", autouse=True)
def setup_test_database():
    """Set up test database before running tests."""
    from app.database import init_db
    init_db()
    yield


@pytest.fixture
def temp_dir():
    """Create a temporary directory for test files."""
    with tempfile.TemporaryDirectory() as tmpdir:
        yield tmpdir
