import os

os.environ.setdefault("JWT_SECRET", "test_secret_for_pytest")

import pytest
from fastapi.testclient import TestClient
from uuid import uuid4

from app.db.init_db import seed_users
from app.main import app


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as test_client:
        yield test_client


def auth_header(client: TestClient, username: str, password: str) -> dict[str, str]:
    response = client.post("/api/login", json={"username": username, "password": password})
    assert response.status_code == 200
    token = response.json()["token"]
    return {"Authorization": f"Bearer {token}"}


def test_login_admin(client: TestClient):
    response = client.post("/api/login", json={"username": "admin", "password": "admin123"})
    assert response.status_code == 200
    assert "token" in response.json()


def test_products_are_public(client: TestClient):
    response = client.get("/api/productos")
    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_user_cannot_create_product(client: TestClient):
    headers = auth_header(client, "user", "user123")
    response = client.post(
        "/api/productos",
        data={"nombre": "Libro test", "precio": "10", "activo": "true"},
        headers=headers,
    )
    assert response.status_code == 403


def test_admin_can_create_update_delete_product(client: TestClient):
    headers = auth_header(client, "admin", "admin123")
    created = client.post(
        "/api/productos",
        data={"nombre": "Libro test", "precio": "10", "activo": "true"},
        headers=headers,
    )
    assert created.status_code == 201
    product_id = created.json()["_id"]

    updated = client.put(
        f"/api/productos/{product_id}",
        json={"nombre": "Libro actualizado", "precio": 12.5, "activo": False},
        headers=headers,
    )
    assert updated.status_code == 200
    assert updated.json()["nombre"] == "Libro actualizado"

    deleted = client.delete(f"/api/productos/{product_id}", headers=headers)
    assert deleted.status_code == 200
    assert deleted.json()["message"] == "Producto eliminado"


def test_admin_can_list_users(client: TestClient):
    headers = auth_header(client, "admin", "admin123")
    response = client.get("/api/users", headers=headers)
    assert response.status_code == 200
    assert all("password" not in user for user in response.json())


def test_product_validation_returns_structured_422(client: TestClient):
    headers = auth_header(client, "admin", "admin123")
    response = client.post(
        "/api/productos",
        data={"nombre": "   ", "precio": "-1", "activo": "true"},
        headers=headers,
    )
    assert response.status_code == 422
    body = response.json()
    assert body["error"] == "Datos de entrada invalidos"
    assert isinstance(body["details"], list)


def test_invalid_user_role_returns_structured_422(client: TestClient):
    headers = auth_header(client, "admin", "admin123")
    response = client.post(
        "/api/users",
        json={"username": f"role_{uuid4().hex[:8]}", "password": "pass1234", "role": "owner"},
        headers=headers,
    )
    assert response.status_code == 422
    assert response.json()["error"] == "Datos de entrada invalidos"


def test_public_register_cannot_create_admin(client: TestClient):
    username = f"public_{uuid4().hex[:8]}"
    response = client.post(
        "/api/register",
        json={"username": username, "password": "pass1234", "role": "admin"},
    )
    assert response.status_code == 422
    assert response.json()["error"] == "Datos de entrada invalidos"

    safe_response = client.post(
        "/api/register",
        json={"username": username, "password": "pass1234"},
    )
    assert safe_response.status_code == 201
    assert safe_response.json()["user"]["role"] == "user"


def test_duplicate_user_returns_conflict(client: TestClient):
    headers = auth_header(client, "admin", "admin123")
    username = f"dup_{uuid4().hex[:8]}"
    payload = {"username": username, "password": "pass1234", "role": "user"}

    created = client.post("/api/users", json=payload, headers=headers)
    assert created.status_code == 201

    duplicate = client.post("/api/users", json=payload, headers=headers)
    assert duplicate.status_code == 409
    assert duplicate.json()["error"] == "El usuario ya existe"

    client.delete(f"/api/users/{created.json()['_id']}", headers=headers)


def test_not_found_returns_unified_error(client: TestClient):
    headers = auth_header(client, "admin", "admin123")
    response = client.put(
        "/api/productos/999999",
        json={"nombre": "No existe"},
        headers=headers,
    )
    assert response.status_code == 404
    assert response.json()["error"] == "Producto no encontrado"


def test_product_update_rejects_explicit_null(client: TestClient):
    headers = auth_header(client, "admin", "admin123")
    created = client.post(
        "/api/productos",
        data={"nombre": "Libro null", "precio": "10", "activo": "true"},
        headers=headers,
    )
    assert created.status_code == 201
    product_id = created.json()["_id"]

    response = client.put(
        f"/api/productos/{product_id}",
        json={"nombre": None},
        headers=headers,
    )

    assert response.status_code == 422
    assert response.json()["error"] == "Datos de entrada invalidos"

    client.delete(f"/api/productos/{product_id}", headers=headers)


def test_normal_user_cannot_change_own_role(client: TestClient):
    admin_headers = auth_header(client, "admin", "admin123")
    users = client.get("/api/users", headers=admin_headers).json()
    user_id = next(user["_id"] for user in users if user["username"] == "user")

    user_headers = auth_header(client, "user", "user123")
    response = client.put(f"/api/users/{user_id}", json={"role": "admin"}, headers=user_headers)

    assert response.status_code == 403
    assert response.json()["error"] == "Solo admin puede cambiar roles"


def test_user_update_rejects_explicit_null(client: TestClient):
    admin_headers = auth_header(client, "admin", "admin123")
    users = client.get("/api/users", headers=admin_headers).json()
    user_id = next(user["_id"] for user in users if user["username"] == "user")

    response = client.put(f"/api/users/{user_id}", json={"role": None}, headers=admin_headers)

    assert response.status_code == 422
    assert response.json()["error"] == "Datos de entrada invalidos"


def test_seed_recreates_missing_default_user(client: TestClient):
    admin_headers = auth_header(client, "admin", "admin123")
    users = client.get("/api/users", headers=admin_headers).json()
    user_id = next(user["_id"] for user in users if user["username"] == "user")

    deleted = client.delete(f"/api/users/{user_id}", headers=admin_headers)
    assert deleted.status_code == 200

    seed_users()

    recreated_login = client.post(
        "/api/login",
        json={"username": "user", "password": "user123"},
    )
    assert recreated_login.status_code == 200


def test_upload_rejects_non_image_file(client: TestClient):
    headers = auth_header(client, "admin", "admin123")
    response = client.post(
        "/api/productos",
        data={"nombre": "Archivo malo", "precio": "10", "activo": "true"},
        files={"imagen": ("bad.txt", b"not an image", "text/plain")},
        headers=headers,
    )
    assert response.status_code == 400
    assert response.json()["error"] == "Extension de imagen no permitida"


def test_upload_rejects_fake_image_content(client: TestClient):
    headers = auth_header(client, "admin", "admin123")
    response = client.post(
        "/api/productos",
        data={"nombre": "Imagen falsa", "precio": "10", "activo": "true"},
        files={"imagen": ("fake.png", b"not a real png", "image/png")},
        headers=headers,
    )
    assert response.status_code == 400
    assert response.json()["error"] == "Contenido de imagen no valido"
