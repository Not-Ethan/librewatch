"""Unit tests for Task 1: Project Setup."""

import pytest
from pathlib import Path


class TestRequirements:
    """Tests for requirements.txt."""

    def test_requirements_file_exists(self):
        """Verify requirements.txt exists."""
        req_path = Path(__file__).parent.parent.parent / "requirements.txt"
        assert req_path.exists(), "requirements.txt should exist"

    def test_requirements_contains_fastapi(self):
        """Verify FastAPI is in requirements."""
        req_path = Path(__file__).parent.parent.parent / "requirements.txt"
        content = req_path.read_text()
        assert "fastapi" in content.lower(), "FastAPI should be in requirements"

    def test_requirements_contains_sqlalchemy(self):
        """Verify SQLAlchemy is in requirements."""
        req_path = Path(__file__).parent.parent.parent / "requirements.txt"
        content = req_path.read_text()
        assert "sqlalchemy" in content.lower(), "SQLAlchemy should be in requirements"

    def test_requirements_contains_pytest(self):
        """Verify pytest is in requirements."""
        req_path = Path(__file__).parent.parent.parent / "requirements.txt"
        content = req_path.read_text()
        assert "pytest" in content.lower(), "pytest should be in requirements"

    def test_requirements_contains_jinja2(self):
        """Verify Jinja2 is in requirements."""
        req_path = Path(__file__).parent.parent.parent / "requirements.txt"
        content = req_path.read_text()
        assert "jinja2" in content.lower(), "Jinja2 should be in requirements"


class TestPackageStructure:
    """Tests for package structure."""

    def test_app_package_importable(self):
        """Verify app package can be imported."""
        import app
        assert app is not None

    def test_app_has_version(self):
        """Verify app package has __version__."""
        from app import __version__
        assert __version__ is not None
        assert isinstance(__version__, str)
        assert len(__version__) > 0

    def test_app_routes_package_importable(self):
        """Verify app.routes package can be imported."""
        from app import routes
        assert routes is not None

    def test_tests_package_exists(self):
        """Verify tests package exists."""
        import tests
        assert tests is not None


class TestAppVersion:
    """Tests for app version."""

    def test_version_format(self):
        """Verify version follows semantic versioning format."""
        from app import __version__
        parts = __version__.split(".")
        assert len(parts) >= 2, "Version should have at least major.minor"
        # Should be numeric parts
        assert parts[0].isdigit(), "Major version should be numeric"
        assert parts[1].isdigit(), "Minor version should be numeric"
