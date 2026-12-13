"""Unit tests for the shared API exception handler and domain errors."""

from django.http import Http404
from rest_framework import status
from rest_framework.exceptions import (
    AuthenticationFailed,
    NotAuthenticated,
    PermissionDenied,
    ValidationError,
)
from rest_framework.test import APIRequestFactory

from apps.common.exceptions import ConflictError, custom_exception_handler


def _make_context() -> dict[str, object]:
    factory = APIRequestFactory()
    return {"request": factory.get("/"), "view": None}


def test_validation_error_dict_returns_consistent_envelope() -> None:
    """Field-level ValidationError should return code, message, and details dict."""
    exc = ValidationError({"email": ["Enter a valid email address."]})

    response = custom_exception_handler(exc, _make_context())

    assert response is not None
    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert response.data == {
        "error": {
            "code": "validation_error",
            "message": "Validation failed.",
            "details": {"email": ["Enter a valid email address."]},
        }
    }


def test_validation_error_list_wraps_into_non_field_errors() -> None:
    """List-level ValidationError should populate message and non_field_errors details."""
    exc = ValidationError(["Password is too common."])

    response = custom_exception_handler(exc, _make_context())

    assert response is not None
    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert response.data == {
        "error": {
            "code": "validation_error",
            "message": "Password is too common.",
            "details": {"non_field_errors": ["Password is too common."]},
        }
    }


def test_authentication_errors_return_401_envelope() -> None:
    """NotAuthenticated and AuthenticationFailed should format with 401 and empty details."""
    for exc, expected_code in [
        (NotAuthenticated(), "not_authenticated"),
        (AuthenticationFailed("Invalid credentials."), "authentication_failed"),
    ]:
        response = custom_exception_handler(exc, _make_context())
        assert response is not None
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
        assert response.data["error"]["code"] == expected_code
        assert isinstance(response.data["error"]["message"], str)
        assert response.data["error"]["details"] == {}


def test_permission_denied_returns_403_envelope() -> None:
    """PermissionDenied should return 403 in the standard error shape."""
    response = custom_exception_handler(PermissionDenied("Admin only."), _make_context())

    assert response is not None
    assert response.status_code == status.HTTP_403_FORBIDDEN
    assert response.data == {
        "error": {
            "code": "permission_denied",
            "message": "Admin only.",
            "details": {},
        }
    }


def test_http404_returns_404_envelope() -> None:
    """Django Http404 should return 404 in the standard error shape."""
    response = custom_exception_handler(Http404("Event not found."), _make_context())

    assert response is not None
    assert response.status_code == status.HTTP_404_NOT_FOUND
    assert response.data["error"]["code"] == "not_found"
    assert response.data["error"]["details"] == {}


def test_domain_conflict_error_returns_409_envelope() -> None:
    """Custom AppError subclasses should map directly to their HTTP status and envelope."""
    exc = ConflictError(
        code="email_already_exists",
        message="A user with this email already exists.",
        details={"email": ["Already registered."]},
    )

    response = custom_exception_handler(exc, _make_context())

    assert response is not None
    assert response.status_code == status.HTTP_409_CONFLICT
    assert response.data == {
        "error": {
            "code": "email_already_exists",
            "message": "A user with this email already exists.",
            "details": {"email": ["Already registered."]},
        }
    }


def test_unhandled_exception_returns_none() -> None:
    """Unexpected server exceptions should pass through as None for 500 handling."""
    response = custom_exception_handler(RuntimeError("boom"), _make_context())

    assert response is None
