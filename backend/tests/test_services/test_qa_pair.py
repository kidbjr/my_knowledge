from app.services.qa_pair import (
    list_qa_pairs,
    get_qa,
    get_qa_or_404,
    create_qa,
    update_qa,
    delete_qa,
    batch_import,
)
from app.schemas.qa_pair import QAPairCreate, QAPairUpdate
from app.core.exceptions import NotFoundError
from tests.conftest import create_test_kb, create_test_qa


def test_list_qa_pairs_empty(session):
    kb = create_test_kb(session, id="kb1")
    items, total = list_qa_pairs(session, "kb1")
    assert total == 0


def test_list_qa_pairs_filter_kb(session):
    kb1 = create_test_kb(session, id="kb1")
    kb2 = create_test_kb(session, id="kb2")
    create_test_qa(session, "kb1", id="qa1")
    create_test_qa(session, "kb2", id="qa2")

    items, total = list_qa_pairs(session, "kb1")
    assert total == 1
    assert items[0].id == "qa1"


def test_list_qa_pairs_search(session):
    kb = create_test_kb(session, id="kb1")
    create_test_qa(session, "kb1", id="qa1", question="如何部署")
    create_test_qa(session, "kb1", id="qa2", question="数据库配置")

    items, total = list_qa_pairs(session, "kb1", search="部署")
    assert total == 1
    assert items[0].id == "qa1"


def test_list_qa_pairs_category(session):
    kb = create_test_kb(session, id="kb1")
    create_test_qa(session, "kb1", id="qa1", category="后端")
    create_test_qa(session, "kb1", id="qa2", category="前端")

    items, total = list_qa_pairs(session, "kb1", category="前端")
    assert total == 1


def test_list_qa_pairs_pagination(session):
    kb = create_test_kb(session, id="kb1")
    for i in range(5):
        create_test_qa(session, "kb1", id=f"qa{i}")

    items, total = list_qa_pairs(session, "kb1", skip=1, limit=2)
    assert total == 5
    assert len(items) == 2


def test_get_qa_not_found(session):
    assert get_qa(session, "nonexistent") is None


def test_get_qa_or_404_raises(session):
    try:
        get_qa_or_404(session, "nonexistent")
        assert False
    except NotFoundError:
        pass


def test_get_qa_or_404_kb_mismatch(session):
    create_test_kb(session, id="kb1")
    qa = create_test_qa(session, "kb1", id="qa1")
    try:
        get_qa_or_404(session, "qa1", kb_id="kb2")
        assert False
    except NotFoundError:
        pass


def test_create_qa(session):
    kb = create_test_kb(session, id="kb1")
    data = QAPairCreate(question="新问题", answer="新答案", tags="tag1", category="cat1")
    qa = create_qa(session, "kb1", data)
    assert qa.question == "新问题"
    assert qa.answer == "新答案"


def test_update_qa(session):
    kb = create_test_kb(session, id="kb1")
    qa = create_test_qa(session, "kb1", id="qa1", question="旧问题", answer="旧答案")
    data = QAPairUpdate(question="新问题")
    updated = update_qa(session, qa, data)
    assert updated.question == "新问题"
    assert updated.answer == "旧答案"  # unchanged


def test_delete_qa(session):
    kb = create_test_kb(session, id="kb1")
    qa = create_test_qa(session, "kb1", id="qa1")
    delete_qa(session, qa)
    assert get_qa(session, "qa1") is None


def test_batch_import_valid_csv(session):
    kb = create_test_kb(session, id="kb1")
    csv = "question,answer,tags,category\nQ1,A1,t1,c1\nQ2,A2,t2,c2"
    created, errors = batch_import(session, "kb1", csv)
    assert created == 2
    assert errors == []


def test_batch_import_missing_columns(session):
    kb = create_test_kb(session, id="kb1")
    csv = "wrong,columns\n1,2"
    created, errors = batch_import(session, "kb1", csv)
    assert created == 0
    assert len(errors) > 0


def test_batch_import_empty_rows_skipped(session):
    kb = create_test_kb(session, id="kb1")
    csv = "question,answer\n,,\nQ1,A1"
    created, errors = batch_import(session, "kb1", csv)
    assert created == 1
