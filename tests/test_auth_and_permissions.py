from fastapi.testclient import TestClient


def test_health_endpoint(client: TestClient):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_buyer_can_login_and_read_profile(client: TestClient, buyer_token: str):
    response = client.get(
        "/auth/me", headers={"Authorization": f"Bearer {buyer_token}"}
    )

    assert response.status_code == 200
    body = response.json()
    assert body["username"] == "buyer1"
    assert body["role"] == "buyer"


def test_admin_can_access_admin_routes(client: TestClient, admin_token: str):
    response = client.post(
        "/leads",
        json={"name": "Nuevo lead"},
        headers={"Authorization": f"Bearer {admin_token}"},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["lead"] == {"name": "Nuevo lead"}
    assert body["created_by"] == "admin1"


def test_buyer_cannot_use_admin_only_routes(client: TestClient, buyer_token: str):
    response = client.post(
        "/properties/ingest",
        json={"title": "Apartamento demo"},
        headers={"Authorization": f"Bearer {buyer_token}"},
    )

    assert response.status_code == 403
    assert response.json()["detail"] == "No tienes permisos para acceder a este recurso"


def test_missing_token_is_rejected(client: TestClient):
    response = client.post("/chat/messages", json={"text": "hola"})

    assert response.status_code == 401
    assert response.json()["detail"] == "Token inválido o ausente"
