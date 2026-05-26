class TestLogin:
    def test_login_success(self, client, session):
        from app.services.user_service import create_first_admin
        create_first_admin(session, email="test@example.com", display_name="Test", password="123456")
        resp = client.post("/api/v1/auth/login", json={"email": "test@example.com", "password": "123456"})
        assert resp.status_code == 200
        data = resp.json()
        assert data["code"] == 0
        assert "access_token" in data["data"]

    def test_login_wrong_password(self, client, session):
        from app.services.user_service import create_first_admin
        create_first_admin(session, email="fail@example.com", display_name="Fail", password="right")
        resp = client.post("/api/v1/auth/login", json={"email": "fail@example.com", "password": "wrong"})
        assert resp.status_code == 401

    def test_login_nonexistent_user(self, client):
        resp = client.post("/api/v1/auth/login", json={"email": "no@user.com", "password": "123456"})
        assert resp.status_code == 401

    def test_login_invited_user(self, client, session):
        from app.models.user import User
        import uuid
        u = User(id=str(uuid.uuid4()), email="invited@test.com", display_name="Inv", role="member", status="invited")
        session.add(u)
        session.commit()
        resp = client.post("/api/v1/auth/login", json={"email": "invited@test.com", "password": "123456"})
        assert resp.status_code == 401


class TestRegister:
    def test_register_first_admin(self, client, session):
        resp = client.post("/api/v1/auth/register", json={
            "email": "admin@new.com", "display_name": "Admin", "password": "admin123"
        })
        assert resp.status_code == 200
        data = resp.json()
        assert "access_token" in data["data"]

    def test_register_invited_user(self, client, session):
        from app.services.user_service import invite_user
        invite_user(session, "invited@test.com", "admin-id")
        resp = client.post("/api/v1/auth/register", json={
            "email": "invited@test.com", "display_name": "NewUser", "password": "pass123"
        })
        assert resp.status_code == 200
        data = resp.json()
        assert "access_token" in data["data"]

    def test_register_uninvited_when_users_exist(self, client, session):
        from tests.conftest import create_test_user
        create_test_user(session, email="existing@test.com")
        resp = client.post("/api/v1/auth/register", json={
            "email": "uninvited@test.com", "display_name": "X", "password": "pass123"
        })
        assert resp.status_code == 400

    def test_register_already_active(self, client, session):
        from tests.conftest import create_test_user
        create_test_user(session, email="active@test.com", status="active")
        resp = client.post("/api/v1/auth/register", json={
            "email": "active@test.com", "display_name": "X", "password": "pass123"
        })
        assert resp.status_code == 400


class TestSetupPassword:
    def test_success(self, client, session):
        from app.models.user import User
        from app.core.security import create_access_token
        import uuid
        u = User(id=str(uuid.uuid4()), email="nopass@test.com", display_name="NP", role="member", status="active")
        session.add(u)
        session.commit()
        token = create_access_token({"sub": u.id, "role": u.role})
        resp = client.post("/api/v1/auth/setup-password", json={"password": "newpass123"},
                           headers={"Authorization": f"Bearer {token}"})
        assert resp.status_code == 200

    def test_already_has_password(self, client, auth_headers):
        resp = client.post("/api/v1/auth/setup-password", json={"password": "newpass123"},
                           headers=auth_headers)
        assert resp.status_code == 400

    def test_password_too_short(self, client, session):
        from app.models.user import User
        from app.core.security import create_access_token
        import uuid
        u = User(id=str(uuid.uuid4()), email="short@test.com", display_name="S", role="member", status="active")
        session.add(u)
        session.commit()
        token = create_access_token({"sub": u.id, "role": u.role})
        resp = client.post("/api/v1/auth/setup-password", json={"password": "12345"},
                           headers={"Authorization": f"Bearer {token}"})
        assert resp.status_code == 400

    def test_unauthorized(self, client):
        resp = client.post("/api/v1/auth/setup-password", json={"password": "newpass123"})
        assert resp.status_code == 403


class TestLogout:
    def test_logout_format(self, client):
        resp = client.post("/api/v1/auth/logout")
        assert resp.status_code == 200
        data = resp.json()
        assert data["code"] == 0
        assert data["message"] == "ok"


def test_health(client):
    resp = client.get("/api/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"
