"""
Backend API tests using pytest.
Tests all endpoints and error handling.
"""

import pytest
import requests
import os
from dotenv import load_dotenv

load_dotenv()

API_URL = "http://localhost:8000"


@pytest.fixture
def api_url():
    return API_URL


def test_health_check(api_url):
    """Test health check endpoint."""
    response = requests.get(f"{api_url}/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"


def test_start_interview_valid(api_url):
    """Test starting an interview with valid parameters."""
    response = requests.post(
        f"{api_url}/start",
        json={"role": "software_engineer", "persona": "standard"}
    )
    assert response.status_code == 200
    data = response.json()
    assert "session_id" in data
    assert "question" in data
    assert data["role"] == "software_engineer"
    assert data["persona"] == "standard"


def test_start_interview_invalid_role(api_url):
    """Test starting interview with invalid role."""
    response = requests.post(
        f"{api_url}/start",
        json={"role": "invalid_role", "persona": "standard"}
    )
    assert response.status_code == 400


def test_start_interview_invalid_persona(api_url):
    """Test starting interview with invalid persona."""
    response = requests.post(
        f"{api_url}/start",
        json={"role": "software_engineer", "persona": "invalid_persona"}
    )
    assert response.status_code == 400


def test_submit_answer(api_url):
    """Test submitting an answer."""
    # Start interview first
    start_response = requests.post(
        f"{api_url}/start",
        json={"role": "software_engineer", "persona": "standard"}
    )
    session_id = start_response.json()["session_id"]
    
    # Submit answer
    answer_response = requests.post(
        f"{api_url}/answer",
        json={"session_id": session_id, "answer": "I have 5 years of experience in Python."}
    )
    assert answer_response.status_code == 200
    data = answer_response.json()
    assert "question" in data
    assert "conversation" in data


def test_submit_answer_invalid_session(api_url):
    """Test submitting answer with invalid session ID."""
    response = requests.post(
        f"{api_url}/answer",
        json={"session_id": "invalid_session_id", "answer": "Test answer"}
    )
    assert response.status_code == 404


def test_finish_interview(api_url):
    """Test finishing an interview and getting feedback."""
    # Start interview
    start_response = requests.post(
        f"{api_url}/start",
        json={"role": "software_engineer", "persona": "standard"}
    )
    session_id = start_response.json()["session_id"]
    
    # Submit an answer
    requests.post(
        f"{api_url}/answer",
        json={"session_id": session_id, "answer": "I have experience with Python and JavaScript."}
    )
    
    # Finish interview
    finish_response = requests.post(f"{api_url}/finish/{session_id}")
    assert finish_response.status_code == 200
    data = finish_response.json()
    assert "feedback" in data
    feedback = data["feedback"]
    assert "summary" in feedback
    assert "scores" in feedback
    assert "suggestions" in feedback
    assert "practice_prompt" in feedback


def test_get_session(api_url):
    """Test retrieving session information."""
    # Start interview
    start_response = requests.post(
        f"{api_url}/start",
        json={"role": "sales", "persona": "efficient"}
    )
    session_id = start_response.json()["session_id"]
    
    # Get session
    session_response = requests.get(f"{api_url}/session/{session_id}")
    assert session_response.status_code == 200
    data = session_response.json()
    assert data["session_id"] == session_id
    assert data["role"] == "sales"
    assert data["persona"] == "efficient"
    assert "conversation" in data


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

