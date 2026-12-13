"""Smoke tests for API health check endpoint."""

import pytest
from rest_framework import status
from rest_framework.test import APIClient


@pytest.mark.django_db
def test_health_check_returns_ok() -> None:
    """Verify GET /api/health returns 200 OK without authentication."""
    client = APIClient()

    response = client.get("/api/health")

    assert response.status_code == status.HTTP_200_OK
    assert response.json() == {"status": "ok"}
