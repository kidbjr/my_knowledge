from app.services.user_service import (
    get_user_by_email,
    get_user_by_id,
    user_count,
    invite_user,
    activate_user,
    create_first_admin,
    set_password,
    update_user,
    change_password,
    list_users,
    list_invited_users,
)
from tests.conftest import create_test_user


class TestGetUser:
    def test_by_email_found(self, session):
        u = create_test_user(session, email="a@b.com")
        result = get_user_by_email(session, "a@b.com")
        assert result is not None
        assert result.id == u.id

    def test_by_email_not_found(self, session):
        assert get_user_by_email(session, "no@no.com") is None

    def test_by_id_found(self, session):
        u = create_test_user(session)
        result = get_user_by_id(session, u.id)
        assert result is not None

    def test_by_id_not_found(self, session):
        assert get_user_by_id(session, "nonexistent") is None


class TestUserCount:
    def test_zero(self, session):
        assert user_count(session) == 0

    def test_with_users(self, session):
        create_test_user(session, email="u1@t.com")
        create_test_user(session, email="u2@t.com")
        assert user_count(session) == 2


class TestInviteUser:
    def test_success(self, session):
        u = invite_user(session, "new@test.com", "admin-id")
        assert u.email == "new@test.com"
        assert u.status == "invited"
        assert u.role == "member"
        assert u.hashed_password is None

    def test_duplicate(self, session):
        create_test_user(session, email="dup@test.com")
        try:
            invite_user(session, "dup@test.com", "admin-id")
            assert False, "should have raised"
        except ValueError as e:
            assert "已存在" in str(e)


class TestActivateUser:
    def test_activate(self, session):
        u = invite_user(session, "activate@test.com", "admin-id")
        result = activate_user(session, u, "Activated", "newpass123")
        assert result.status == "active"
        assert result.display_name == "Activated"
        assert result.hashed_password is not None


class TestCreateFirstAdmin:
    def test_creates_admin(self, session):
        u = create_first_admin(session, "admin@test.com", "Admin", "admin123")
        assert u.email == "admin@test.com"
        assert u.role == "admin"
        assert u.status == "active"
        assert u.hashed_password is not None


class TestSetPassword:
    def test_sets_password(self, session):
        u = create_test_user(session, password="old")
        old_hash = u.hashed_password
        set_password(session, u, "newpass")
        assert u.hashed_password != old_hash


class TestUpdateUser:
    def test_update_name(self, session):
        u = create_test_user(session, display_name="Old")
        result = update_user(session, u, "NewName")
        assert result.display_name == "NewName"


class TestChangePassword:
    def test_success(self, session):
        u = create_test_user(session, password="oldpass")
        assert change_password(session, u, "oldpass", "newpass") is True

    def test_wrong_old_password(self, session):
        u = create_test_user(session, password="oldpass")
        assert change_password(session, u, "wrong", "newpass") is False

    def test_no_existing_password(self, session):
        from app.models.user import User
        import uuid as _uuid
        u = User(
            id=str(_uuid.uuid4()),
            email="nopass@test.com",
            display_name="NoPass",
            role="member",
            status="invited",
            hashed_password=None,
        )
        session.add(u)
        session.commit()
        assert change_password(session, u, "anything", "newpass") is True


class TestListUsers:
    def test_empty(self, session):
        items, total = list_users(session)
        assert total == 0

    def test_pagination(self, session):
        for i in range(5):
            create_test_user(session, email=f"u{i}@t.com")
        items, total = list_users(session, skip=1, limit=2)
        assert total == 5
        assert len(items) == 2


class TestListInvitedUsers:
    def test_only_invited(self, session):
        create_test_user(session, email="active@t.com", status="active")
        from app.models.user import User
        import uuid as _uuid
        u = User(
            id=str(_uuid.uuid4()), email="invited@t.com", display_name="Inv",
            role="member", status="invited",
        )
        session.add(u)
        session.commit()
        items, total = list_invited_users(session)
        assert total == 1
        assert items[0].email == "invited@t.com"
