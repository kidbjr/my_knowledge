def test_list_kb_unauthorized(client):
    resp = client.get("/api/v1/knowledge-bases")
    assert resp.status_code == 403


def test_create_and_list_kb(client, auth_headers):
    resp = client.post(
        "/api/v1/knowledge-bases",
        json={"name": "测试KB", "description": "desc"},
        headers=auth_headers,
    )
    assert resp.status_code == 200
    data = resp.json()
    kb_id = data["data"]["id"]

    resp = client.get("/api/v1/knowledge-bases", headers=auth_headers)
    assert resp.status_code == 200
    items = resp.json()["data"]["items"]
    assert any(kb["id"] == kb_id for kb in items)


def test_get_kb_404(client, auth_headers):
    resp = client.get("/api/v1/knowledge-bases/nonexistent", headers=auth_headers)
    assert resp.status_code == 404


def test_update_kb(client, auth_headers):
    resp = client.post(
        "/api/v1/knowledge-bases",
        json={"name": "原名称"},
        headers=auth_headers,
    )
    kb_id = resp.json()["data"]["id"]

    resp = client.put(
        f"/api/v1/knowledge-bases/{kb_id}",
        json={"name": "新名称"},
        headers=auth_headers,
    )
    assert resp.status_code == 200
    assert resp.json()["data"]["name"] == "新名称"


def test_delete_kb(client, auth_headers):
    resp = client.post(
        "/api/v1/knowledge-bases",
        json={"name": "待删除"},
        headers=auth_headers,
    )
    kb_id = resp.json()["data"]["id"]

    resp = client.delete(f"/api/v1/knowledge-bases/{kb_id}", headers=auth_headers)
    assert resp.status_code == 200

    resp = client.get(f"/api/v1/knowledge-bases/{kb_id}", headers=auth_headers)
    assert resp.status_code == 404


def test_list_kb_pagination(client, auth_headers):
    for i in range(5):
        client.post(
            "/api/v1/knowledge-bases",
            json={"name": f"KB_{i}"},
            headers=auth_headers,
        )

    resp = client.get("/api/v1/knowledge-bases?skip=1&limit=2", headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert len(data["items"]) == 2
    assert data["total"] == 5
