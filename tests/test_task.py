

def register(client, username=None, password=None, is_admin=None):
    if username is None:
        username = "user1"
    if password is None:
        password = "Rahul@1235"
    if is_admin is None:
        is_admin = False
    return client.post(
        "/auth/register",
        json={"username": username, "password": password, "is_admin": is_admin}
    )


def login(client, username=None, password=None):
    if username is None:
        username = "user1"
    if password is None:
        password = "Rahul@1235"
    resp = client.post(
        "/auth/login", json={"username": username, "password": password})
    return resp.get_json()["access_token"]


# -----------------------------
# TESTS START HERE
# -----------------------------


def test_create_task_requires_jwt(client):
    """POST /tasks should fail without JWT"""
    resp = client.post("/tasks", json={"title": "T1"})
    assert resp.status_code == 401


def test_create_task_success(client):
    """POST /tasks should create a task for logged-in user"""
    register(client)
    token = login(client)

    resp = client.post(
        "/tasks",
        json={"title": "Task1", "description": "desc"},
        headers={"Authorization": f"Bearer {token}"}
    )

    assert resp.status_code == 201
    data = resp.get_json()
    assert data["title"] == "Task1"
    assert data["description"] == "desc"


def test_get_tasks_list(client):
    """GET /tasks should return list with pagination keys"""
    register(client)
    token = login(client)

    # Create 2 tasks
    for i in range(2):
        client.post(
            "/tasks",
            json={"title": f"T{i}"},
            headers={"Authorization": f"Bearer {token}"}
        )

    resp = client.get("/tasks", headers={"Authorization": f"Bearer {token}"})
    assert resp.status_code == 200

    data = resp.get_json()
    assert "tasks" in data
    assert data["current_page"] == 1
    assert data["items_per_page"] == 10
    assert data["total_count"] == 2


def test_get_tasks_filtering(client):
    """GET /tasks?completed=true should filter tasks"""
    register(client)
    token = login(client)

    # Create mixed tasks
    client.post("/tasks", json={"title": "A", "completed": True},
                headers={"Authorization": f"Bearer {token}"})
    client.post("/tasks", json={"title": "B", "completed": False},
                headers={"Authorization": f"Bearer {token}"})

    resp = client.get("/tasks?completed=true",
                      headers={"Authorization": f"Bearer {token}"})
    data = resp.get_json()

    assert len(data["tasks"]) == 1
    assert data["tasks"][0]["completed"] is True


def test_get_single_task_owner_only(client):
    """GET /tasks/<id> only allowed if user owns it OR admin."""

    # User A
    register(client, "u1")
    token1 = login(client, "u1")

    # User B
    register(client, "u2")
    token2 = login(client, "u2")

    # User A creates a task
    resp = client.post(
        "/tasks",
        json={"title": "OwnedTask"},
        headers={"Authorization": f"Bearer {token1}"}
    )
    task_id = resp.get_json()["id"]

    # User B tries to access
    resp = client.get(f"/tasks/{task_id}",
                      headers={"Authorization": f"Bearer {token2}"})
    assert resp.status_code == 403


def test_admin_can_access_any_task(client):
    """Admin should bypass user ownership rules."""

    # Normal user
    register(client, "u1")
    token_user = login(client, "u1")

    # Admin user
    register(client, "admin", "Rahul@1235", is_admin=True)
    token_admin = login(client, "admin")
    # Normal user creates a task
    resp = client.post(
        "/tasks",
        json={"title": "UserTask"},
        headers={"Authorization": f"Bearer {token_user}"}
    )
    resp = resp.get_json()
    task_id = resp.get("id")
    print("Created Task ID:", task_id)

    # Admin can access it
    resp = client.get(
        f"/tasks/{task_id}", headers={"Authorization": f"Bearer {token_admin}"})
    assert resp.status_code == 200
    # print("Admin Access Response:", resp.get_json())
    resp = resp.get_json()
    assert resp.get("title") == "UserTask"


def test_update_task_owner_only(client):
    """User cannot update another user's task."""

    register(client, "u1")
    token1 = login(client, "u1")

    register(client, "u2")
    token2 = login(client, "u2")

    # User1 creates task
    resp = client.post(
        "/tasks",
        json={"title": "ToEdit"},
        headers={"Authorization": f"Bearer {token1}"}
    )
    task_id = resp.get_json()["id"]

    # User2 tries to update → forbidden
    resp = client.put(
        f"/tasks/{task_id}",
        json={"title": "Hacked"},
        headers={"Authorization": f"Bearer {token2}"}
    )

    assert resp.status_code == 403


def test_update_task_success(client):
    """User should update own task."""
    register(client, "u1")
    token = login(client, "u1")
    print(token)
    # Create task
    resp = client.post(
        "/tasks",
        json={"title": "Original"},
        headers={"Authorization": f"Bearer {token}"}
    )
    task_id = resp.get_json()["id"]
    print("Created Task ID for update:", task_id)

    # Update
    resp = client.put(
        f"/tasks/{task_id}",
        json={"title": "Updated"},
        headers={"Authorization": f"Bearer {token}"}
    )

    assert resp.status_code == 200
    assert resp.get_json()["title"] == "Updated"


def test_delete_task_owner_only(client):
    """User cannot delete another user's task."""
    register(client, "a")
    tokenA = login(client, "a")

    register(client, "b")
    tokenB = login(client, "b")

    # A creates a task
    resp = client.post(
        "/tasks",
        json={"title": "DeleteMe"},
        headers={"Authorization": f"Bearer {tokenA}"}
    )
    task_id = resp.get_json()["id"]

    # B tries deleting → forbidden
    resp = client.delete(
        f"/tasks/{task_id}",
        headers={"Authorization": f"Bearer {tokenB}"}
    )
    assert resp.status_code == 403


def test_delete_task_success(client):
    """User can delete own task."""
    register(client, "u1")
    token = login(client, "u1")

    # create
    resp = client.post(
        "/tasks",
        json={"title": "WillDelete"},
        headers={"Authorization": f"Bearer {token}"}
    )
    task_id = resp.get_json()["id"]

    resp = client.delete(
        f"/tasks/{task_id}",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert resp.status_code == 200
    assert resp.get_json()["message"] == "Deleted"
