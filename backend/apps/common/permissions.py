"""Shared DRF permission classes."""

from rest_framework.permissions import BasePermission
from rest_framework.request import Request
from rest_framework.views import APIView


class IsAdmin(BasePermission):
    """Allow access only to authenticated users holding the ADMIN role."""

    message = "Admin privileges are required to perform this action."

    def has_permission(self, request: Request, view: APIView) -> bool:
        """Check `is_admin` rather than `is_staff` (reserved for Django Admin)."""
        user = getattr(request, "user", None)
        return bool(user and user.is_authenticated and user.is_admin)
