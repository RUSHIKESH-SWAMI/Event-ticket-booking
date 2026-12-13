"""Shared pytest fixtures for the backend test suite."""

import pytest
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import RefreshToken

from apps.accounts.tests.factories import UserFactory

User = get_user_model()


@pytest.fixture
def api_client() -> APIClient:
    """Return an unauthenticated DRF APIClient."""
    return APIClient()


@pytest.fixture
def user(db) -> User:
    """Return a persisted regular user."""
    return UserFactory()


@pytest.fixture
def admin_user(db) -> User:
    """Return a persisted admin user."""
    return UserFactory(role=User.Role.ADMIN)


@pytest.fixture
def auth_client(user: User) -> APIClient:
    """Return an APIClient authenticated via JWT Bearer token as a regular user."""
    client = APIClient()
    access_token = str(RefreshToken.for_user(user).access_token)
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {access_token}")
    return client


@pytest.fixture
def admin_client(admin_user: User) -> APIClient:
    """Return an APIClient authenticated via JWT Bearer token as an admin user."""
    client = APIClient()
    access_token = str(RefreshToken.for_user(admin_user).access_token)
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {access_token}")
    return client
