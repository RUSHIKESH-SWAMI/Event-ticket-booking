"""Unit tests for shared DRF permission classes."""

from types import SimpleNamespace

import pytest
from django.contrib.auth import get_user_model
from django.contrib.auth.models import AnonymousUser
from rest_framework.test import APIRequestFactory

from apps.accounts.tests.factories import UserFactory
from apps.common.permissions import IsAdmin

User = get_user_model()


def _request_for(user: object) -> object:
    request = APIRequestFactory().get("/")
    request.user = user
    return request


@pytest.mark.django_db
def test_is_admin_allows_admin_user(admin_user: User) -> None:
    """IsAdmin grants permission to authenticated users with ADMIN role."""
    permission = IsAdmin()

    assert permission.has_permission(_request_for(admin_user), None) is True


@pytest.mark.django_db
def test_is_admin_denies_regular_user(user: User) -> None:
    """IsAdmin denies permission to regular non-admin users."""
    permission = IsAdmin()

    assert permission.has_permission(_request_for(user), None) is False


def test_is_admin_denies_anonymous_user() -> None:
    """IsAdmin denies permission to unauthenticated anonymous requests."""
    permission = IsAdmin()

    assert permission.has_permission(_request_for(AnonymousUser()), None) is False
    assert permission.has_permission(SimpleNamespace(user=None), None) is False


@pytest.mark.django_db
def test_is_admin_checks_is_admin_rather_than_is_staff() -> None:
    """Django Admin is_staff flag alone does not grant API admin permission."""
    staff_non_admin = UserFactory(role=User.Role.USER, is_staff=True)
    permission = IsAdmin()

    assert staff_non_admin.is_staff is True
    assert staff_non_admin.is_admin is False
    assert permission.has_permission(_request_for(staff_non_admin), None) is False
