"""Business logic services for the accounts app."""

from django.contrib.auth import get_user_model

User = get_user_model()


def register_user(
    *,
    email: str,
    password: str,
    first_name: str = "",
    last_name: str = "",
) -> User:
    """Create a standard user account; public registration never grants ADMIN role."""
    return User.objects.create_user(
        email=email,
        password=password,
        first_name=first_name,
        last_name=last_name,
        role=User.Role.USER,
    )
