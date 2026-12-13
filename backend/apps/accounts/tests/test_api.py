"""API integration tests for authentication endpoints."""

import pytest
from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.test import APIClient

from apps.accounts.tests.factories import UserFactory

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


@pytest.mark.django_db
def test_register_duplicate_email_case_insensitive_returns_409(api_client: APIClient) -> None:
    """Registering with an existing email in different casing returns 409 in standard error format."""
    UserFactory(email="a@x.com")

    response = api_client.post(
        REGISTER_URL,
        {"email": "A@x.com", "password": "ValidPassword123!"},
        format="json",
    )

    assert response.status_code == status.HTTP_409_CONFLICT
    body = response.json()
    assert body["error"]["code"] == "email_already_exists"
    assert body["error"]["message"]
    assert "email" in body["error"]["details"]


@pytest.mark.django_db
@pytest.mark.parametrize(
    ("payload", "expected_field"),
    [
        ({"password": "ValidPassword123!"}, "email"),
        ({"email": "user@example.com"}, "password"),
        ({"email": "not-an-email", "password": "ValidPassword123!"}, "email"),
    ],
)
def test_register_missing_or_invalid_fields_returns_400(
    api_client: APIClient,
    payload: dict[str, str],
    expected_field: str,
) -> None:
    """Missing email/password or invalid email format returns 400 validation_error."""
    response = api_client.post(REGISTER_URL, payload, format="json")

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    body = response.json()
    assert body["error"]["code"] == "validation_error"
    assert expected_field in body["error"]["details"]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "weak_password",
    [
        "short1!",  # too short (< 8)
        "123456789",  # fully numeric
        "password",  # common password
    ],
)
def test_register_weak_password_returns_400(
    api_client: APIClient,
    weak_password: str,
) -> None:
    """Passwords failing Django AUTH_PASSWORD_VALIDATORS are rejected with 400."""
    response = api_client.post(
        REGISTER_URL,
        {"email": "weakpw@example.com", "password": weak_password},
        format="json",
    )

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    body = response.json()
    assert body["error"]["code"] == "validation_error"
    assert "password" in body["error"]["details"]


@pytest.mark.django_db
def test_register_ignores_role_escalation_attempt(api_client: APIClient) -> None:
    """Sending role='admin' in registration payload still creates a USER account."""
    response = api_client.post(
        REGISTER_URL,
        {
            "email": "attacker@example.com",
            "password": "ValidPassword123!",
            "role": User.Role.ADMIN,
        },
        format="json",
    )

    assert response.status_code == status.HTTP_201_CREATED
    body = response.json()
    assert body["role"] == User.Role.USER
    created = User.objects.get(email="attacker@example.com")
    assert created.role == User.Role.USER
    assert created.is_admin is False
