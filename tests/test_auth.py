def test_register_success(client):
    resp = client.post(
        "/auth/register", json={"username": "test", "password": "Rahul@1235"})
    data = resp.get_json()
    assert resp.status_code == 201
    assert data["message"] == "User created"


def test_register_duplicate_user(client):
    client.post("/auth/register",
                json={"username": "testdup", "password": "Rahul@1235"})
    resp = client.post(
        "/auth/register", json={"username": "testdup", "password": "Rahul@1235"})
    assert resp.status_code == 400
    assert "User already exists" in resp.get_json()["message"]


def test_login_success(client):
    client.post("/auth/register",
                json={"username": "test", "password": "Rahul@1235"})
    resp = client.post(
        "/auth/login", json={"username": "test", "password": "Rahul@1235"})
    data = resp.get_json()

    assert resp.status_code == 200
    assert "access_token" in data


def test_login_invalid_credentials(client):
    resp = client.post(
        "/auth/login", json={"username": "nope", "password": "wrong"})
    assert resp.status_code == 401
    assert "Invalid credentials" in resp.get_json()["message"]
