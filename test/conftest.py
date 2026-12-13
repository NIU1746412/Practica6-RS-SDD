import pytest

from src.app import create_app


@pytest.fixture()
def app():
    aplicacio = create_app()
    aplicacio.config.update(TESTING=True, SECRET_KEY="proves")
    return aplicacio


@pytest.fixture()
def client(app):
    return app.test_client()
