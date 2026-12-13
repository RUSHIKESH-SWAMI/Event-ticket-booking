"""API integration tests for authentication endpoints."""

import pytest
from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.test import APIClient

User = get_user_model()

REGISTER_URL = "/api/auth/register"


@pytest.mark.django_db
def test_register_happy_path_creates_user_and_omits_password(api_client: APIClient) -> None:
    """POST /api/auth/register returns 201, user fields without password, and persists user."""
    payload = {
        "email": "New.User@Example.COM",
        "password": "ValidPassword123!",
        "first_name": "New",
        "last_name": "User",
    }

    response = api_client.post(REGISTER_URL, payload, format="json")

    assert response.status_code == status.HTTP_201_CREATED
    body = response.json()
    assert set(body.keys()) == {"id", "email", "first_name", "last_name", "role"}
    assert body["email"] == "new.user@example.com"
    assert body["first_name"] == "New"
    assert body["last_name"] == "User"
    assert body["role"] == User.Role.USER
    assert "password" not in body

    created = User.objects.get(id=body["id"])
    assert created.email == "new.user@example.com"
    assert created.check_password("ValidPassword123!") is True
    assert created.role == User.Role.USER


@pytest.mark.django_db
def test_register_allows_optional_first_and_last_name(api_client: APIClient) -> None:
    """POST /api/auth/register succeeds when optional name fields are omitted."""
    payload = {
        "email": "minimal@example.com",
        "password": "ValidPassword123!",
    }

    response = api_client.post(REGISTER_URL, payload, format="json")

    assert response.status_code == status.HTTP_201_CREATED
    body = response.json()
    assert body["email"] == "minimal@example.com"
    assert body["first_name"] == ""
    assert body["last_name"] == ""
    assert body["role"] == User.Role.USER
