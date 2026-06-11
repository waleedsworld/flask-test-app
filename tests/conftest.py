"""Shared pytest fixtures for the Flask Card App test suite."""

import pytest

import app as flask_app


@pytest.fixture
def app():
    """The Flask application, configured for testing."""
    flask_app.app.config.update(TESTING=True)
    return flask_app.app


@pytest.fixture
def client(app):
    """A test client backed by the application under test."""
    return app.test_client()
