"""API integration tests for authentication endpoints."""

import pytest
from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.test import APIClient

from apps.accounts.tests.factories import UserFactory

User = get_user_model()

REGISTER_URL = "/api/auth/register"
LOGIN_URL = "/api/auth/login"
ME_URL = "/api/auth/me"
REFRESH_URL = "/api/auth/refresh"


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
    """Duplicate email (case-insensitive) returns 409 in standard error format."""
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


@pytest.mark.django_db
def test_login_valid_credentials_returns_tokens_and_user(api_client: APIClient) -> None:
    """POST /api/auth/login returns access, refresh, and user profile including role."""
    user = UserFactory(
        email="alice@example.com",
        password="StrongPassword123!",
        first_name="Alice",
        last_name="Smith",
        role=User.Role.ADMIN,
    )

    response = api_client.post(
        LOGIN_URL,
        {"email": "alice@example.com", "password": "StrongPassword123!"},
        format="json",
    )

    assert response.status_code == status.HTTP_200_OK
    body = response.json()
    assert set(body.keys()) == {"access", "refresh", "user"}
    assert isinstance(body["access"], str) and body["access"]
    assert isinstance(body["refresh"], str) and body["refresh"]
    assert body["user"] == {
        "id": user.id,
        "email": "alice@example.com",
        "first_name": "Alice",
        "last_name": "Smith",
        "role": User.Role.ADMIN,
    }


@pytest.mark.django_db
def test_login_email_is_case_insensitive(api_client: APIClient) -> None:
    """Login matches user email regardless of input casing."""
    UserFactory(email="caseuser@example.com", password="StrongPassword123!")

    response = api_client.post(
        LOGIN_URL,
        {"email": "CaseUser@EXAMPLE.com", "password": "StrongPassword123!"},
        format="json",
    )

    assert response.status_code == status.HTTP_200_OK
    assert response.json()["user"]["email"] == "caseuser@example.com"


@pytest.mark.django_db
def test_login_wrong_password_and_unknown_email_return_identical_401(
    api_client: APIClient,
) -> None:
    """Wrong password and unknown email return 401 with the exact same generic message."""
    UserFactory(email="real@example.com", password="StrongPassword123!")

    wrong_pw_resp = api_client.post(
        LOGIN_URL,
        {"email": "real@example.com", "password": "WrongPassword999!"},
        format="json",
    )
    unknown_email_resp = api_client.post(
        LOGIN_URL,
        {"email": "nobody@example.com", "password": "StrongPassword123!"},
        format="json",
    )

    assert wrong_pw_resp.status_code == status.HTTP_401_UNAUTHORIZED
    assert unknown_email_resp.status_code == status.HTTP_401_UNAUTHORIZED
    assert wrong_pw_resp.json() == unknown_email_resp.json()
    error = wrong_pw_resp.json()["error"]
    assert error["code"] == "invalid_credentials"
    assert error["message"] == "Invalid email or password."


@pytest.mark.django_db
@pytest.mark.parametrize(
    ("payload", "expected_field"),
    [
        ({"password": "StrongPassword123!"}, "email"),
        ({"email": "user@example.com"}, "password"),
    ],
)
def test_login_missing_fields_returns_400(
    api_client: APIClient,
    payload: dict[str, str],
    expected_field: str,
) -> None:
    """Login with missing email or password returns 400 validation_error."""
    response = api_client.post(LOGIN_URL, payload, format="json")

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    body = response.json()
    assert body["error"]["code"] == "validation_error"
    assert expected_field in body["error"]["details"]


@pytest.mark.django_db
def test_me_requires_authentication(api_client: APIClient) -> None:
    """GET /api/auth/me without a token returns 401 in standard error format."""
    response = api_client.get(ME_URL)

    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    body = response.json()
    assert body["error"]["code"] == "not_authenticated"
    assert body["error"]["details"] == {}


@pytest.mark.django_db
def test_me_rejects_invalid_bearer_token(api_client: APIClient) -> None:
    """GET /api/auth/me with an invalid JWT returns 401."""
    api_client.credentials(HTTP_AUTHORIZATION="Bearer invalid.jwt.token")

    response = api_client.get(ME_URL)

    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    body = response.json()
    assert body["error"]["code"] == "token_not_valid"


@pytest.mark.django_db
def test_me_returns_current_user_with_valid_token(
    auth_client: APIClient,
    user: User,
) -> None:
    """GET /api/auth/me with valid Bearer JWT returns the authenticated user profile."""
    response = auth_client.get(ME_URL)

    assert response.status_code == status.HTTP_200_OK
    assert response.json() == {
        "id": user.id,
        "email": user.email,
        "first_name": user.first_name,
        "last_name": user.last_name,
        "role": user.role,
    }


@pytest.mark.django_db
def test_refresh_with_valid_token_returns_new_access_token(
    api_client: APIClient,
    user: User,
) -> None:
    """POST /api/auth/refresh with a valid refresh token returns a new access token."""
    from rest_framework_simplejwt.tokens import RefreshToken

    refresh_token = str(RefreshToken.for_user(user))

    response = api_client.post(REFRESH_URL, {"refresh": refresh_token}, format="json")

    assert response.status_code == status.HTTP_200_OK
    body = response.json()
    assert isinstance(body.get("access"), str) and body["access"]


@pytest.mark.django_db
def test_refresh_with_invalid_token_returns_401(api_client: APIClient) -> None:
    """POST /api/auth/refresh with an invalid refresh token returns 401."""
    response = api_client.post(REFRESH_URL, {"refresh": "invalid.refresh.token"}, format="json")

    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    assert response.json()["error"]["code"] == "token_not_valid"
