import os

import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text

os.environ["APP_ENV"] = "development"
os.environ["AUTH_PROVIDER"] = "mock"
os.environ["MOCK_AUTH_SECRET"] = "test-mock-secret-value"
os.environ["LLM_PROVIDER"] = "mock"
os.environ["STT_PROVIDER"] = "mock"
os.environ["STORAGE_PROVIDER"] = "mock"
os.environ["PAYMENT_PROVIDER"] = "mock"
os.environ.setdefault(
    "TEST_DATABASE_URL",
    "postgresql+psycopg://speaksmart:speaksmart_dev@127.0.0.1:5432/speaksmart_test",
)
os.environ["DATABASE_URL"] = os.environ["TEST_DATABASE_URL"]

from app.core.config import get_settings  # noqa: E402
from app.db.session import reset_engine  # noqa: E402
from app.main import create_app  # noqa: E402


def _alembic_config() -> Config:
    config = Config("alembic.ini")
    config.set_main_option("sqlalchemy.url", os.environ["DATABASE_URL"])
    return config


@pytest.fixture(scope="session", autouse=True)
def prepare_database() -> None:
    get_settings.cache_clear()
    reset_engine()
    engine = create_engine(os.environ["DATABASE_URL"])
    with engine.begin() as connection:
        connection.execute(text("DROP SCHEMA public CASCADE"))
        connection.execute(text("CREATE SCHEMA public"))
    engine.dispose()
    command.upgrade(_alembic_config(), "head")
    yield
    reset_engine()


@pytest.fixture()
def client() -> TestClient:
    get_settings.cache_clear()
    reset_engine()
    with TestClient(create_app()) as test_client:
        yield test_client
