"""
Job description tests.
"""
import pytest
from fastapi import status


def test_create_job_requires_auth(client):
    """Test that job creation requires authentication."""
    response = client.post(
        "/upload-job",
        json={
            "title": "Backend Developer",
            "description": "Python FastAPI PostgreSQL"
        }
    )
    
    assert response.status_code == status.HTTP_401_UNAUTHORIZED


def test_create_job_authenticated(client, auth_headers):
    """Test job creation with authentication."""
    response = client.post(
        "/upload-job",
        json={
            "title": "Backend Developer",
            "description": "We are looking for a backend developer with Python, FastAPI, and PostgreSQL skills."
        },
        headers=auth_headers
    )
    
    assert response.status_code == status.HTTP_201_CREATED
    data = response.json()
    assert "job_id" in data
    assert "required_skills" in data
    assert isinstance(data["required_skills"], list)
