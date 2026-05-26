def test_login_success(client, session):
    from app.services.user_service import create_first_admin
    create_first_admin(session, email="test@example.com", display_name="Test", password="123456")
    resp = client.post("/api/v1/auth/login", json={"email": "test@example.com", "password": "123456"})
    assert resp.status_code == 200
    data = resp.json()
    assert data["code"] == 0
    assert "access_token" in data["data"]


def test_login_failure(client, session):
    from app.services.user_service import create_first_admin
    create_first_admin(session, email="fail@example.com", display_name="Fail", password="right")
    resp = client.post("/api/v1/auth/login", json={"email": "fail@example.com", "password": "wrong"})
    assert resp.status_code == 401


def test_logout_format(client):
    resp = client.post("/api/v1/auth/logout")
    assert resp.status_code == 200
    data = resp.json()
    assert data["code"] == 0
    assert data["message"] == "ok"


def test_health(client):
    resp = client.get("/api/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"
