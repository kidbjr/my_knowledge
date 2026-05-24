from app.services.knowledge_base import (
    list_kbs,
    get_kb,
    get_kb_or_404,
    create_kb,
    update_kb,
    delete_kb,
)
from app.schemas.knowledge_base import KnowledgeBaseCreate, KnowledgeBaseUpdate
from app.core.exceptions import NotFoundError
from tests.conftest import create_test_kb


def test_list_kbs_empty(session):
    items, total = list_kbs(session)
    assert total == 0
    assert items == []


def test_list_kbs_with_data(session):
    for i in range(5):
        create_test_kb(session, id=str(1000 + i), name=f"KB_{i}")

    items, total = list_kbs(session)
    assert total == 5
    assert len(items) == 5


def test_list_kbs_pagination(session):
    for i in range(10):
        create_test_kb(session, id=str(2000 + i), name=f"KB_{i}")

    items, total = list_kbs(session, skip=2, limit=3)
    assert total == 10
    assert len(items) == 3


def test_list_kbs_search(session):
    create_test_kb(session, id="3001", name="Python开发")
    create_test_kb(session, id="3002", name="Java开发")
    create_test_kb(session, id="3003", name="运维部署")

    items, total = list_kbs(session, search="开发")
    assert total == 2


def test_get_kb_found(session):
    kb = create_test_kb(session, id="4001")
    result = get_kb(session, "4001")
    assert result is not None
    assert result.name == kb.name


def test_get_kb_not_found(session):
    result = get_kb(session, "nonexistent")
    assert result is None


def test_get_kb_or_404_raises(session):
    try:
        get_kb_or_404(session, "nonexistent")
        assert False, "should have raised"
    except NotFoundError:
        pass


def test_get_kb_or_404_returns(session):
    kb = create_test_kb(session, id="4002")
    result = get_kb_or_404(session, "4002")
    assert result.id == "4002"


def test_create_kb(session):
    data = KnowledgeBaseCreate(name="新知识库", description="描述")
    kb = create_kb(session, data)
    assert kb.name == "新知识库"
    assert kb.id is not None


def test_update_kb(session):
    kb = create_test_kb(session, id="5001", name="旧名称")
    data = KnowledgeBaseUpdate(name="新名称")
    updated = update_kb(session, kb, data)
    assert updated.name == "新名称"


def test_delete_kb(session):
    kb = create_test_kb(session, id="6001")
    delete_kb(session, kb)
    assert get_kb(session, "6001") is None
