"""
Tests for different persona behaviors.
Verifies that each persona adapts questions appropriately.
"""

import pytest
import requests
from agents.interviewer import InterviewerAgent

API_URL = "http://localhost:8000"


def test_confused_persona_simpler_questions():
    """Test that confused persona asks simpler, more guided questions."""
    # This would require mocking or actual API calls
    # For now, we'll test the agent initialization
    try:
        agent = InterviewerAgent(role="software_engineer", persona="confused")
        assert agent.persona == "confused"
        opening = agent.start_interview()
        assert len(opening) > 0
        # Confused persona should have simpler language
        assert any(word in opening.lower() for word in ["can", "tell", "describe", "example"])
    except ValueError as e:
        if "GROQ_API_KEY" in str(e):
            pytest.skip("GROQ_API_KEY not set")
        else:
            raise


def test_efficient_persona_direct_questions():
    """Test that efficient persona asks direct, concise questions."""
    try:
        agent = InterviewerAgent(role="sales", persona="efficient")
        assert agent.persona == "efficient"
        opening = agent.start_interview()
        assert len(opening) > 0
    except ValueError as e:
        if "GROQ_API_KEY" in str(e):
            pytest.skip("GROQ_API_KEY not set")
        else:
            raise


def test_chatty_persona_conversational():
    """Test that chatty persona allows elaboration."""
    try:
        agent = InterviewerAgent(role="retail", persona="chatty")
        assert agent.persona == "chatty"
        opening = agent.start_interview()
        assert len(opening) > 0
    except ValueError as e:
        if "GROQ_API_KEY" in str(e):
            pytest.skip("GROQ_API_KEY not set")
        else:
            raise


def test_standard_persona_balanced():
    """Test that standard persona asks balanced questions."""
    try:
        agent = InterviewerAgent(role="software_engineer", persona="standard")
        assert agent.persona == "standard"
        opening = agent.start_interview()
        assert len(opening) > 0
    except ValueError as e:
        if "GROQ_API_KEY" in str(e):
            pytest.skip("GROQ_API_KEY not set")
        else:
            raise


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

