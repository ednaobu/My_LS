"""Shared test setup: every test gets its own fresh, empty database."""
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.db import Base, get_session
from app.main import app


@pytest.fixture
def client(tmp_path):
    # 1. A brand-new SQLite file in a temporary folder, just for this test.
    engine = create_engine(f"sqlite:///{tmp_path / 'test.db'}")
    Base.metadata.create_all(engine)

    # 2. Tell the app: "use this test database instead of the real one".
    def get_test_session():
        with Session(engine) as session:
            yield session

    app.dependency_overrides[get_session] = get_test_session

    # 3. Hand the test a fake HTTP client that calls the app directly.
    yield TestClient(app)

    # 4. Clean up after the test.
    app.dependency_overrides.clear()
    engine.dispose()
