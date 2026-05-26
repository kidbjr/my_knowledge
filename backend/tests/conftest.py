import uuid
from collections.abc import Generator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.database import Base, get_db


# ===== Test Database =====

@pytest.fixture(scope="function")
def engine():
    engine = create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    Base.metadata.create_all(bind=engine)
    yield engine
    Base.metadata.drop_all(bind=engine)
    engine.dispose()


@pytest.fixture(scope="function")
def session(engine) -> Generator[Session, None, None]:
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# ===== FastAPI Test Client =====

@pytest.fixture(scope="function")
def client(session: Session) -> TestClient:
    from app.main import app

    def override_get_db():
        try:
            yield session
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


# ===== Auth helper =====

@pytest.fixture(scope="function")
def auth_headers(client: TestClient, session: Session) -> dict:
    from app.models.user import User
    from app.services.user_service import create_first_admin

    existing = session.query(User).filter_by(email="admin@test.com").first()
    if not existing:
        create_first_admin(session, email="admin@test.com", display_name="Admin", password="123456")
    resp = client.post("/api/v1/auth/login", json={"email": "admin@test.com", "password": "123456"})
    data = resp.json()
    token = data["data"]["access_token"]
    return {"Authorization": f"Bearer {token}"}


# ===== Mock Weaviate =====

class FakeWeaviateClient:
    """Minimal fake for tests that mock the Weaviate module."""
    pass


@pytest.fixture(scope="function", autouse=True)
def mock_weaviate(mocker):
    """Auto-mock weaviate to prevent any real connections during tests."""
    mocker.patch("app.weaviate.client.get_weaviate_client")
    mocker.patch("app.weaviate.client.init_schema")
    mocker.patch("app.services.vector_index.get_weaviate_client")
    mocker.patch("app.services.vector_index._get_collection")


# ===== Mock Embedding =====

@pytest.fixture(scope="function", autouse=True)
def mock_embedding(mocker):
    """Auto-mock embeddings to prevent real DashScope API calls."""
    mocker.patch("app.embeddings.dashscope.get_embedding", return_value=[0.1] * 1024)
    mocker.patch("app.embeddings.dashscope.get_embeddings", return_value=[[0.1] * 1024])


# ===== Helpers =====

def create_test_kb(db: Session, **kwargs):
    from app.models.knowledge_base import KnowledgeBase
    kb = KnowledgeBase(
        id=kwargs.get("id", str(uuid.uuid4())),
        name=kwargs.get("name", "测试知识库"),
        description=kwargs.get("description", "测试描述"),
        kb_type=kwargs.get("kb_type", "qa"),
        status=kwargs.get("status", "active"),
    )
    db.add(kb)
    db.commit()
    db.refresh(kb)
    return kb


def create_test_qa(db: Session, kb_id: str, **kwargs):
    from app.models.qa_pair import QAPair
    qa = QAPair(
        id=kwargs.get("id", str(uuid.uuid4())),
        kb_id=kb_id,
        question=kwargs.get("question", "测试问题"),
        answer=kwargs.get("answer", "测试答案"),
        tags=kwargs.get("tags"),
        category=kwargs.get("category"),
    )
    db.add(qa)
    db.commit()
    db.refresh(qa)
    return qa
