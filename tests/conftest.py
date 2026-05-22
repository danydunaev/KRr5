from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.storage import room_manager, storage


@pytest.fixture(autouse=True)
def clear_storage() -> None:
    storage.reset()
    room_manager.reset()
    yield
    storage.reset()
    room_manager.reset()


@pytest.fixture()
def client() -> TestClient:
    return TestClient(app)
