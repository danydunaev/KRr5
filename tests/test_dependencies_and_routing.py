from __future__ import annotations


def auth_headers(user_id: int = 10, role: str = "user") -> dict[str, str]:
    return {"X-User-Id": str(user_id), "X-User-Role": role}


def test_users_me_returns_current_user(client) -> None:
    response = client.get("/users/me", headers=auth_headers(10))

    assert response.status_code == 200
    assert response.json() == {"id": 10, "role": "user"}


def test_missing_x_user_id_returns_401(client) -> None:
    response = client.get("/users/me")

    assert response.status_code == 401


def test_regular_user_gets_403_for_admin_stats(client) -> None:
    response = client.get("/admin/stats", headers=auth_headers(10))

    assert response.status_code == 403


def test_admin_gets_stats_for_all_tasks(client) -> None:
    client.post("/tasks", headers=auth_headers(10), json={"title": "Aaa", "description": None, "status": "todo", "priority": 1})
    client.post("/tasks", headers=auth_headers(10), json={"title": "Bbb", "description": None, "status": "in_progress", "priority": 2})
    client.post("/tasks", headers=auth_headers(11), json={"title": "Ccc", "description": None, "status": "done", "priority": 5})

    response = client.get("/admin/stats", headers=auth_headers(99, "admin"))

    assert response.status_code == 200
    assert response.json() == {
        "total_tasks": 3,
        "by_status": {"todo": 1, "in_progress": 1, "done": 1},
    }


def test_regular_user_cannot_delete_foreign_task(client) -> None:
    client.post("/tasks", headers=auth_headers(10), json={"title": "Aaa", "description": None, "status": "todo", "priority": 1})

    response = client.delete("/tasks/1", headers=auth_headers(11))

    assert response.status_code == 404


def test_admin_can_delete_foreign_task(client) -> None:
    client.post("/tasks", headers=auth_headers(10), json={"title": "Aaa", "description": None, "status": "todo", "priority": 1})

    response = client.delete("/admin/tasks/1", headers=auth_headers(99, "admin"))

    assert response.status_code == 200
    assert client.get("/tasks/1", headers=auth_headers(10)).status_code == 404


def test_openapi_routes_are_grouped_by_tags(client) -> None:
    openapi = client.app.openapi()

    assert openapi["paths"]["/tasks"]["post"]["tags"] == ["tasks"]
    assert openapi["paths"]["/users/me"]["get"]["tags"] == ["users"]
    assert openapi["paths"]["/admin/stats"]["get"]["tags"] == ["admin"]


def test_health_route_reports_env(client, monkeypatch) -> None:
    monkeypatch.setenv("APP_ENV", "docker")

    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "env": "docker"}
