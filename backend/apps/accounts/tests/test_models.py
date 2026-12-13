"""Unit tests for the custom User model and UserManager."""

import pytest
from django.contrib.auth import get_user_model

User = get_user_model()


@pytest.mark.django_db
def test_create_user_lowercases_email_and_hashes_password() -> None:
    """create_user should store email lowercased, hash password, and default role to USER."""
    raw_password = "StrongPass123!"
    user = User.objects.create_user(
        email="Alice.Smith@Example.COM",
        password=raw_password,
        first_name="Alice",
        last_name="Smith",
    )

    assert user.email == "alice.smith@example.com"
    assert user.password != raw_password
    assert user.check_password(raw_password) is True
    assert user.role == User.Role.USER
    assert user.is_admin is False
    assert user.is_staff is False
    assert user.is_superuser is False
    assert str(user) == "alice.smith@example.com"


@pytest.mark.django_db
@pytest.mark.parametrize("bad_email", ["", "   ", None])
def test_create_user_without_email_raises_value_error(bad_email: str | None) -> None:
    """create_user should raise ValueError when email is missing or blank."""
    with pytest.raises(ValueError, match="Email"):
        User.objects.create_user(email=bad_email, password="StrongPass123!")  # type: ignore[arg-type]


@pytest.mark.django_db
def test_create_superuser_sets_admin_role_and_flags() -> None:
    """create_superuser should grant ADMIN role, is_staff, is_superuser, and is_admin."""
    admin = User.objects.create_superuser(
        email="Admin@Example.COM",
        password="AdminPass123!",
    )

    assert admin.email == "admin@example.com"
    assert admin.role == User.Role.ADMIN
    assert admin.is_admin is True
    assert admin.is_staff is True
    assert admin.is_superuser is True


@pytest.mark.django_db
@pytest.mark.parametrize(
    "overrides",
    [
        {"is_staff": False},
        {"is_superuser": False},
        {"role": User.Role.USER},
    ],
)
def test_create_superuser_requires_admin_flags(overrides: dict[str, object]) -> None:
    """create_superuser should reject overrides that disable staff, superuser, or ADMIN role."""
    with pytest.raises(ValueError):
        User.objects.create_superuser(
            email="badadmin@example.com",
            password="AdminPass123!",
            **overrides,
        )
