class TestListUsers:
    def test_admin_can_list(self, client, session):
        from app.core.security import create_access_token
        from tests.conftest import create_test_user
        admin = create_test_user(session, email="admin2@test.com", role="admin")
        token = create_access_token({"sub": admin.id, "role": "admin"})
        headers = {"Authorization": f"Bearer {token}"}

        resp = client.get("/api/v1/admin/users", headers=headers)
        assert resp.status_code == 200
        data = resp.json()["data"]
        assert "items" in data
        assert "total" in data

    def test_non_admin_forbidden(self, client, session):
        from app.core.security import create_access_token
        from tests.conftest import create_test_user
        member = create_test_user(session, email="member1@test.com", role="member")
        token = create_access_token({"sub": member.id, "role": "member"})
        headers = {"Authorization": f"Bearer {token}"}
        resp = client.get("/api/v1/admin/users", headers=headers)
        assert resp.status_code == 403

    def test_unauthenticated(self, client):
        resp = client.get("/api/v1/admin/users")
        assert resp.status_code == 403

    def test_pagination(self, client, session):
        from app.core.security import create_access_token
        from tests.conftest import create_test_user
        admin = create_test_user(session, email="admin3@test.com", role="admin")
        token = create_access_token({"sub": admin.id, "role": "admin"})
        headers = {"Authorization": f"Bearer {token}"}

        for i in range(5):
            create_test_user(session, email=f"list{i}@test.com")

        resp = client.get("/api/v1/admin/users?skip=1&limit=2", headers=headers)
        assert resp.status_code == 200
        data = resp.json()["data"]
        assert len(data["items"]) == 2


class TestInviteUser:
    def test_invite_success(self, client, session):
        from app.core.security import create_access_token
        from tests.conftest import create_test_user
        admin = create_test_user(session, email="admin_inv@test.com", role="admin")
        token = create_access_token({"sub": admin.id, "role": "admin"})
        headers = {"Authorization": f"Bearer {token}"}

        resp = client.post("/api/v1/admin/invitations", json={"email": "newuser@test.com"}, headers=headers)
        assert resp.status_code == 200
        data = resp.json()["data"]
        assert data["email"] == "newuser@test.com"
        assert data["status"] == "invited"

    def test_invite_duplicate(self, client, session):
        from app.core.security import create_access_token
        from tests.conftest import create_test_user
        admin = create_test_user(session, email="admin_dup@test.com", role="admin")
        create_test_user(session, email="dup@test.com")
        token = create_access_token({"sub": admin.id, "role": "admin"})
        headers = {"Authorization": f"Bearer {token}"}

        resp = client.post("/api/v1/admin/invitations", json={"email": "dup@test.com"}, headers=headers)
        assert resp.status_code == 400

    def test_empty_email(self, client, session):
        from app.core.security import create_access_token
        from tests.conftest import create_test_user
        admin = create_test_user(session, email="admin_empty@test.com", role="admin")
        token = create_access_token({"sub": admin.id, "role": "admin"})
        headers = {"Authorization": f"Bearer {token}"}

        resp = client.post("/api/v1/admin/invitations", json={"email": ""}, headers=headers)
        assert resp.status_code == 400

    def test_non_admin_forbidden(self, client, session):
        from app.core.security import create_access_token
        from tests.conftest import create_test_user
        member = create_test_user(session, email="member2@test.com", role="member")
        token = create_access_token({"sub": member.id, "role": "member"})
        headers = {"Authorization": f"Bearer {token}"}
        resp = client.post("/api/v1/admin/invitations", json={"email": "x@test.com"}, headers=headers)
        assert resp.status_code == 403


class TestListInvitations:
    def test_list(self, client, session):
        from app.core.security import create_access_token
        from tests.conftest import create_test_user
        admin = create_test_user(session, email="admin_li@test.com", role="admin")
        token = create_access_token({"sub": admin.id, "role": "admin"})
        headers = {"Authorization": f"Bearer {token}"}

        from app.services.user_service import invite_user
        invite_user(session, "inv1@test.com", admin.id)
        invite_user(session, "inv2@test.com", admin.id)

        resp = client.get("/api/v1/admin/invitations", headers=headers)
        assert resp.status_code == 200
        data = resp.json()["data"]
        assert data["total"] == 2


class TestCancelInvitation:
    def test_cancel(self, client, session):
        from app.core.security import create_access_token
        from tests.conftest import create_test_user
        admin = create_test_user(session, email="admin_cancel@test.com", role="admin")
        token = create_access_token({"sub": admin.id, "role": "admin"})
        headers = {"Authorization": f"Bearer {token}"}

        from app.services.user_service import invite_user
        invited = invite_user(session, "cancel@test.com", admin.id)

        resp = client.delete(f"/api/v1/admin/invitations/{invited.id}", headers=headers)
        assert resp.status_code == 200

    def test_cancel_nonexistent(self, client, session):
        from app.core.security import create_access_token
        from tests.conftest import create_test_user
        admin = create_test_user(session, email="admin_404@test.com", role="admin")
        token = create_access_token({"sub": admin.id, "role": "admin"})
        headers = {"Authorization": f"Bearer {token}"}

        resp = client.delete("/api/v1/admin/invitations/nonexistent", headers=headers)
        assert resp.status_code == 404

    def test_non_admin_forbidden(self, client, session):
        from app.core.security import create_access_token
        from tests.conftest import create_test_user
        member = create_test_user(session, email="member3@test.com", role="member")
        token = create_access_token({"sub": member.id, "role": "member"})
        headers = {"Authorization": f"Bearer {token}"}
        resp = client.delete("/api/v1/admin/invitations/some-id", headers=headers)
        assert resp.status_code == 403
