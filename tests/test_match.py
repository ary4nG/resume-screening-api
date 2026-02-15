"""
Matching tests.
"""
import pytest
from fastapi import status


def test_match_requires_auth(client):
    """Test that matching requires authentication."""
    response = client.post(
        "/match",
        json={"resume_id": 1, "job_id": 1}
    )
    
    assert response.status_code == status.HTTP_401_UNAUTHORIZED


def test_predict_shortlist_requires_auth(client):
    """Test that prediction requires authentication."""
    response = client.get("/predict-shortlist/1/1")
    
    assert response.status_code == status.HTTP_401_UNAUTHORIZED
