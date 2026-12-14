"""Tests for JWT authentication."""
from http import HTTPStatus

import pytest

pytestmark = pytest.mark.django_db

CREDENTIALS = {"username": "author", "password": "Pass-1234"}


def get_tokens(client):
    return client.post("/api/v1/jwt/create/", CREDENTIALS).data


def test_get_tokens(anon_client, author):
    response = anon_client.post("/api/v1/jwt/create/", CREDENTIALS)

    assert response.status_code == HTTPStatus.OK
    assert {"access", "refresh"} <= set(response.data)


def test_wrong_password(anon_client, author):
    response = anon_client.post(
        "/api/v1/jwt/create/", {"username": "author", "password": "wrong"}
    )
    assert response.status_code == HTTPStatus.UNAUTHORIZED


def test_access_token_works(anon_client, author):
    access = get_tokens(anon_client)["access"]
    anon_client.credentials(HTTP_AUTHORIZATION=f"Bearer {access}")

    response = anon_client.post("/api/v1/posts/", {"text": "With JWT"})

    assert response.status_code == HTTPStatus.CREATED
    assert response.data["author"] == "author"


def test_refresh_and_verify(anon_client, author):
    tokens = get_tokens(anon_client)

    refreshed = anon_client.post(
        "/api/v1/jwt/refresh/", {"refresh": tokens["refresh"]}
    )
    verified = anon_client.post(
        "/api/v1/jwt/verify/", {"token": refreshed.data["access"]}
    )

    assert refreshed.status_code == HTTPStatus.OK
    assert verified.status_code == HTTPStatus.OK


def test_invalid_token_is_rejected(anon_client):
    response = anon_client.post("/api/v1/jwt/verify/", {"token": "invalid"})
    assert response.status_code == HTTPStatus.UNAUTHORIZED
