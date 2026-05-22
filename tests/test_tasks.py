from __future__ import annotations


def auth_headers(user_id: int = 10, role: str = "user") -> dict[str, str]:
    return {"X-User-Id": str(user_id), "X-User-Role": role}


def test_create_task_success(client) -> None:
    response = client.post(
        "/tasks",
        headers=auth_headers(),
        json={
            "title": "Подготовить тесты",
            "description": "Написать интеграционные тесты для основных сценариев",
            "status": "todo",
            "priority": 4,
        },
    )

    assert response.status_code == 201
    assert response.json() == {
        "id": 1,
        "title": "Подготовить тесты",
        "description": "Написать интеграционные тесты для основных сценариев",
        "status": "todo",
        "priority": 4,
        "owner_id": 10,
    }


def test_create_task_invalid_title_returns_422(client) -> None:
    response = client.post(
        "/tasks",
        headers=auth_headers(),
        json={"title": "hi", "description": None, "status": "todo", "priority": 3},
    )

    assert response.status_code == 422


def test_missing_user_header_returns_401(client) -> None:
    response = client.get("/tasks")

    assert response.status_code == 401


def test_user_sees_only_own_tasks(client) -> None:
    client.post(
        "/tasks",
        headers=auth_headers(10),
        json={"title": "Task 1", "description": None, "status": "todo", "priority": 2},
    )
    client.post(
        "/tasks",
        headers=auth_headers(11),
        json={"title": "Task 2", "description": None, "status": "done", "priority": 5},
    )

    response = client.get("/tasks", headers=auth_headers(10))

    assert response.status_code == 200
    assert response.json() == [
        {"id": 1, "title": "Task 1", "description": None, "status": "todo", "priority": 2, "owner_id": 10}
    ]


def test_filter_tasks_by_status_and_min_priority(client) -> None:
    client.post(
        "/tasks",
        headers=auth_headers(10),
        json={"title": "Task 1", "description": None, "status": "todo", "priority": 2},
    )
    client.post(
        "/tasks",
        headers=auth_headers(10),
        json={"title": "Task 2", "description": None, "status": "in_progress", "priority": 4},
    )
    client.post(
        "/tasks",
        headers=auth_headers(10),
        json={"title": "Task 3", "description": None, "status": "done", "priority": 5},
    )

    response = client.get("/tasks?status=done&min_priority=4", headers=auth_headers(10))

    assert response.status_code == 200
    assert response.json() == [
        {"id": 3, "title": "Task 3", "description": None, "status": "done", "priority": 5, "owner_id": 10}
    ]


def test_update_task_status_success(client) -> None:
    client.post(
        "/tasks",
        headers=auth_headers(10),
        json={"title": "Task 1", "description": None, "status": "todo", "priority": 2},
    )

    response = client.patch(
        "/tasks/1/status",
        headers=auth_headers(10),
        json={"status": "done"},
    )

    assert response.status_code == 200
    assert response.json()["status"] == "done"


def test_get_foreign_or_missing_task_returns_404(client) -> None:
    client.post(
        "/tasks",
        headers=auth_headers(10),
        json={"title": "Task 1", "description": None, "status": "todo", "priority": 2},
    )

    foreign_response = client.get("/tasks/1", headers=auth_headers(11))
    missing_response = client.get("/tasks/999", headers=auth_headers(10))

    assert foreign_response.status_code == 404
    assert missing_response.status_code == 404


def test_delete_task_success(client) -> None:
    client.post(
        "/tasks",
        headers=auth_headers(10),
        json={"title": "Task 1", "description": None, "status": "todo", "priority": 2},
    )

    response = client.delete("/tasks/1", headers=auth_headers(10))

    assert response.status_code == 204
    assert client.get("/tasks/1", headers=auth_headers(10)).status_code == 404
