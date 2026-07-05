"""
Pytest yapılandırması ve paylaşılan fixture'lar.

Her test için izole, in-memory SQLite veritabanı kullanılır;
böylece testler birbirini etkilemez ve üretim verisi risk altına girmez.
"""

import pytest
from fastapi.testclient import TestClient
from sqlmodel import Session, SQLModel, create_engine
from sqlmodel.pool import StaticPool

from app.main import app
from app.db.session import get_session

# ── Paylaşılan Fixture'lar ──────────────────────────────────────────────────


@pytest.fixture(name="engine")
def engine_fixture():
    """Her test oturumu için bellekte izole SQLite motoru oluşturur."""
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    SQLModel.metadata.create_all(engine)
    yield engine
    SQLModel.metadata.drop_all(engine)


@pytest.fixture(name="session")
def session_fixture(engine):
    """Test veritabanı oturumu sağlar."""
    with Session(engine) as session:
        yield session


@pytest.fixture(name="client")
def client_fixture(session):
    """
    FastAPI TestClient'ı gerçek DB yerine test oturumuna yönlendirir.
    Her test kendi izole veritabanında çalışır.
    """

    def get_session_override():
        yield session

    app.dependency_overrides[get_session] = get_session_override
    client = TestClient(app)
    yield client
    app.dependency_overrides.clear()
