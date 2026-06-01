from __future__ import annotations

import json
import os
import sys
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from uuid import uuid4


BASE_URL = os.getenv("BASE_URL", "http://127.0.0.1:3000")


class ApiError(AssertionError):
    pass


def request(method: str, path: str, *, body=None, headers=None, expected=200):
    request_headers = {"Accept": "application/json"}
    if headers:
        request_headers.update(headers)

    data = None
    if body is not None:
        if isinstance(body, (bytes, bytearray)):
            data = bytes(body)
        else:
            data = json.dumps(body).encode("utf-8")
            request_headers["Content-Type"] = "application/json"

    req = Request(
        f"{BASE_URL}{path}",
        data=data,
        headers=request_headers,
        method=method,
    )

    try:
        with urlopen(req, timeout=10) as response:
            status = response.status
            raw = response.read().decode("utf-8")
    except HTTPError as exc:
        status = exc.code
        raw = exc.read().decode("utf-8")

    try:
        payload = json.loads(raw) if raw else None
    except json.JSONDecodeError:
        payload = raw

    if status != expected:
        raise ApiError(f"{method} {path} returned {status}, expected {expected}: {payload}")
    return payload


def form_request(method: str, path: str, fields: dict[str, str], *, headers=None, expected=200):
    body = urlencode(fields).encode("utf-8")
    merged_headers = {"Content-Type": "application/x-www-form-urlencoded"}
    if headers:
        merged_headers.update(headers)
    return request(method, path, body=body, headers=merged_headers, expected=expected)


def auth_headers(username: str, password: str) -> dict[str, str]:
    payload = request("POST", "/api/login", body={"username": username, "password": password})
    token = payload["token"]
    if not token:
        raise ApiError(f"Login did not return a token for {username}")
    return {"Authorization": f"Bearer {token}"}


def main() -> int:
    created_product_id = None
    created_user_id = None
    registered_user_id = None

    admin_headers = auth_headers("admin", "admin123")
    user_headers = auth_headers("user", "user123")

    try:
        root = request("GET", "/")
        assert root["status"] == "ok"

        products = request("GET", "/api/productos")
        assert isinstance(products, list)

        form_request(
            "POST",
            "/api/productos",
            {"nombre": "Producto no permitido", "precio": "10", "activo": "true"},
            headers=user_headers,
            expected=403,
        )

        created = form_request(
            "POST",
            "/api/productos",
            {"nombre": "Producto despliegue", "precio": "19.95", "activo": "true"},
            headers=admin_headers,
            expected=201,
        )
        created_product_id = created["_id"]
        assert created["nombre"] == "Producto despliegue"

        listed = request("GET", "/api/productos?name=despliegue")
        assert any(product["_id"] == created_product_id for product in listed)

        updated = request(
            "PUT",
            f"/api/productos/{created_product_id}",
            body={"nombre": "Producto despliegue actualizado", "precio": 21.5, "activo": False},
            headers=admin_headers,
        )
        assert updated["activo"] is False

        request(
            "POST",
            "/api/register",
            body={"username": f"bad_{uuid4().hex[:8]}", "password": "pass1234", "role": "admin"},
            expected=422,
        )

        safe_username = f"reg_{uuid4().hex[:8]}"
        registered = request(
            "POST",
            "/api/register",
            body={"username": safe_username, "password": "pass1234"},
            expected=201,
        )
        registered_user_id = registered["user"]["_id"]
        assert registered["user"]["role"] == "user"

        new_username = f"api_{uuid4().hex[:8]}"
        new_user = request(
            "POST",
            "/api/users",
            body={"username": new_username, "password": "pass1234", "role": "user"},
            headers=admin_headers,
            expected=201,
        )
        created_user_id = new_user["_id"]

        promoted = request(
            "PUT",
            f"/api/users/{created_user_id}",
            body={"role": "admin"},
            headers=admin_headers,
        )
        assert promoted["role"] == "admin"

        users = request("GET", "/api/users", headers=admin_headers)
        assert any(user["_id"] == created_user_id for user in users)
        assert all("password" not in user for user in users)

        request("DELETE", f"/api/productos/{created_product_id}", headers=admin_headers)
        created_product_id = None

        print("OK: deployed API smoke test passed")
        return 0
    finally:
        if created_product_id is not None:
            request("DELETE", f"/api/productos/{created_product_id}", headers=admin_headers)
        for user_id in (created_user_id, registered_user_id):
            if user_id is not None:
                request("DELETE", f"/api/users/{user_id}", headers=admin_headers)


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise
