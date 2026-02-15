"""
Resume upload tests.
"""
import pytest
from fastapi import status
from io import BytesIO


def test_upload_resume_requires_auth(client):
    """Test that resume upload requires authentication."""
    files = {"file": ("test.pdf", BytesIO(b"test content"), "application/pdf")}
    response = client.post("/upload-resume", files=files)
    
    assert response.status_code == status.HTTP_401_UNAUTHORIZED


def test_health_endpoint(client):
    """Test health check endpoint."""
    response = client.get("/health")
    
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["status"] == "healthy"


def test_root_endpoint(client):
    """Test root endpoint."""
    response = client.get("/")
    
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["status"] == "healthy"
    assert "version" in data
