class TestGetMe:
    def test_authenticated(self, client, auth_headers):
        resp = client.get("/api/v1/users/me", headers=auth_headers)
        assert resp.status_code == 200
        data = resp.json()["data"]
        assert data["email"] == "admin@test.com"

    def test_unauthenticated(self, client):
        resp = client.get("/api/v1/users/me")
        assert resp.status_code == 403


class TestUpdateMe:
    def test_update_display_name(self, client, auth_headers):
        resp = client.put("/api/v1/users/me", json={"display_name": "NewName"}, headers=auth_headers)
        assert resp.status_code == 200
        assert resp.json()["data"]["display_name"] == "NewName"

    def test_unauthenticated(self, client):
        resp = client.put("/api/v1/users/me", json={"display_name": "X"})
        assert resp.status_code == 403


class TestChangeMyPassword:
    def test_success(self, client, auth_headers):
        resp = client.put("/api/v1/users/me/password", json={
            "old_password": "123456", "new_password": "newpass123"
        }, headers=auth_headers)
        assert resp.status_code == 200

    def test_wrong_old_password(self, client, auth_headers):
        resp = client.put("/api/v1/users/me/password", json={
            "old_password": "wrong", "new_password": "newpass123"
        }, headers=auth_headers)
        assert resp.status_code == 400

    def test_short_new_password(self, client, auth_headers):
        resp = client.put("/api/v1/users/me/password", json={
            "old_password": "123456", "new_password": "12345"
        }, headers=auth_headers)
        assert resp.status_code == 400

    def test_unauthenticated(self, client):
        resp = client.put("/api/v1/users/me/password", json={
            "old_password": "old", "new_password": "newpass123"
        })
        assert resp.status_code == 403
