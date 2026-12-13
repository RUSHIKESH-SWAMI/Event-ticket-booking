"""Shared domain exceptions and DRF exception handler for consistent API errors."""

from typing import Any

from rest_framework import status
from rest_framework.exceptions import APIException, ValidationError
from rest_framework.response import Response
from rest_framework.views import exception_handler


class AppError(Exception):
    """Base domain exception translated into the standard API error envelope."""

    status_code = status.HTTP_400_BAD_REQUEST
    default_code = "application_error"
    default_message = "An error occurred."

    def __init__(
        self,
        message: str | None = None,
        *,
        code: str | None = None,
        details: dict[str, Any] | None = None,
    ) -> None:
        self.message = message or self.default_message
        self.code = code or self.default_code
        self.details = details or {}
        super().__init__(self.message)


class BadRequestError(AppError):
    """Domain error for invalid business inputs (400)."""

    status_code = status.HTTP_400_BAD_REQUEST
    default_code = "bad_request"


class UnauthorizedError(AppError):
    """Domain error for failed authentication (401)."""

    status_code = status.HTTP_401_UNAUTHORIZED
    default_code = "authentication_failed"


class ForbiddenError(AppError):
    """Domain error for unauthorized actions (403)."""

    status_code = status.HTTP_403_FORBIDDEN
    default_code = "permission_denied"


class NotFoundError(AppError):
    """Domain error for missing resources (404)."""

    status_code = status.HTTP_404_NOT_FOUND
    default_code = "not_found"


class ConflictError(AppError):
    """Domain error for state conflicts such as duplicates or sold-out events (409)."""

    status_code = status.HTTP_409_CONFLICT
    default_code = "conflict"


def _error_response(
    *,
    code: str,
    message: str,
    details: dict[str, Any],
    status_code: int,
    headers: dict[str, str] | None = None,
) -> Response:
    payload = {
        "error": {
            "code": code,
            "message": message,
            "details": details,
        }
    }
    return Response(payload, status=status_code, headers=headers)


def _normalize_validation_data(data: Any) -> tuple[str, dict[str, Any]]:
    if isinstance(data, list):
        messages = [str(item) for item in data]
        summary = messages[0] if messages else "Validation failed."
        return summary, {"non_field_errors": messages}

    if isinstance(data, dict):
        details = {str(key): value for key, value in data.items()}
        non_field = details.get("non_field_errors")
        if isinstance(non_field, list) and non_field:
            return str(non_field[0]), details
        return "Validation failed.", details

    return str(data), {}


def _extract_code(exc: Exception) -> str:
    if isinstance(exc, APIException):
        codes = exc.get_codes()
        if isinstance(codes, str):
            return codes
        if isinstance(codes, dict) and isinstance(codes.get("detail"), str):
            return codes["detail"]
        return str(exc.default_code)
    # Http404 and PermissionDenied from Django core translate to standard codes.
    return "not_found"


def custom_exception_handler(exc: Exception, context: dict[str, Any]) -> Response | None:
    """Format all DRF and domain exceptions into {'error': {'code', 'message', 'details'}}."""
    if isinstance(exc, AppError):
        return _error_response(
            code=exc.code,
            message=exc.message,
            details=exc.details,
            status_code=exc.status_code,
        )

    response = exception_handler(exc, context)
    if response is None:
        return None

    headers = dict(response.headers) if response.headers else None

    if isinstance(exc, ValidationError) or response.status_code == status.HTTP_400_BAD_REQUEST:
        message, details = _normalize_validation_data(response.data)
        return _error_response(
            code="validation_error",
            message=message,
            details=details,
            status_code=response.status_code,
            headers=headers,
        )

    message = "An error occurred."
    if isinstance(response.data, dict) and "detail" in response.data:
        message = str(response.data["detail"])
    elif response.data is not None:
        message = str(response.data)

    return _error_response(
        code=_extract_code(exc),
        message=message,
        details={},
        status_code=response.status_code,
        headers=headers,
    )
