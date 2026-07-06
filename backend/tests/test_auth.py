def test_register_returns_tokens(client, disable_rate_limit):
    resp = client.post("/api/v1/auth/register", json={
        "email": "newuser@test.com",
        "full_name": "Nuevo Usuario",
        "password": "Secure123!",
        "is_caregiver": False,
    })
    assert resp.status_code == 201
    data = resp.json()
    assert "access_token" in data
    assert "refresh_token" in data
    assert data["user"]["email"] == "newuser@test.com"


def test_register_duplicate_email_returns_400(client, registered_patient):
    resp = client.post("/api/v1/auth/register", json={
        "email": "patient@test.com",
        "full_name": "Duplicado",
        "password": "Test1234!",
        "is_caregiver": False,
    })
    assert resp.status_code == 400


def test_login_json_success(client, registered_patient):
    resp = client.post("/api/v1/auth/login/json", json={
        "email": "patient@test.com",
        "password": "Test1234!",
    })
    assert resp.status_code == 200
    assert "access_token" in resp.json()


def test_login_wrong_password_returns_401(client, registered_patient):
    resp = client.post("/api/v1/auth/login/json", json={
        "email": "patient@test.com",
        "password": "WrongPass1!",
    })
    assert resp.status_code == 401


def test_refresh_token(client, registered_patient):
    resp = client.post("/api/v1/auth/refresh", json={
        "refresh_token": registered_patient["refresh_token"],
    })
    assert resp.status_code == 200
    assert "access_token" in resp.json()


def test_get_me(client, patient_headers):
    resp = client.get("/api/v1/users/me", headers=patient_headers)
    assert resp.status_code == 200
    assert resp.json()["email"] == "patient@test.com"


def test_get_me_unauthenticated(client):
    resp = client.get("/api/v1/users/me")
    assert resp.status_code == 401


def test_login_rate_limit_after_6_attempts(client, disable_rate_limit):
    import app.core.limiter as limiter_module
    limiter_module.limiter.enabled = True
    for i in range(6):
        resp = client.post("/api/v1/auth/login/json", json={
            "email": "nonexistent@test.com",
            "password": "WrongPass1!",
        })
    assert resp.status_code == 429
    assert "rate_limit_exceeded" in resp.text.lower() or "429" in str(resp.status_code)
