"""
Tests for edge case handling.
Tests empty answers, rambling, abusive content, etc.
"""

import pytest
import requests
from agents.interviewer import InterviewerAgent

API_URL = "http://localhost:8000"


def test_empty_answer_handling():
    """Test that empty answers are handled gracefully."""
    try:
        agent = InterviewerAgent(role="software_engineer", persona="standard")
        response = agent.process_answer("")
        assert len(response) > 0
        assert "answer" in response.lower() or "thoughts" in response.lower()
    except ValueError as e:
        if "GROQ_API_KEY" in str(e):
            pytest.skip("GROQ_API_KEY not set")
        else:
            raise


def test_rambling_answer_handling():
    """Test that rambling answers are handled (truncated and redirected)."""
    try:
        agent = InterviewerAgent(role="sales", persona="efficient")
        rambling = "Well, you know, " * 200  # Very long answer
        response = agent.process_answer(rambling)
        assert len(response) > 0
        # Should redirect or ask for more focused answer
        assert len(response) < len(rambling)
    except ValueError as e:
        if "GROQ_API_KEY" in str(e):
            pytest.skip("GROQ_API_KEY not set")
        else:
            raise


def test_abusive_content_handling():
    """Test that abusive/offensive content is handled appropriately."""
    try:
        agent = InterviewerAgent(role="retail", persona="standard")
        abusive = "This is a stupid question and I hate this."
        response = agent.process_answer(abusive)
        assert len(response) > 0
        # Should redirect to professional tone
        assert "professional" in response.lower() or "respectful" in response.lower()
    except ValueError as e:
        if "GROQ_API_KEY" in str(e):
            pytest.skip("GROQ_API_KEY not set")
        else:
            raise


def test_very_short_answer():
    """Test handling of very short answers."""
    try:
        agent = InterviewerAgent(role="software_engineer", persona="standard")
        short_answer = "Yes."
        response = agent.process_answer(short_answer)
        assert len(response) > 0
        # Should ask for more detail
        assert "more" in response.lower() or "elaborate" in response.lower() or "detail" in response.lower()
    except ValueError as e:
        if "GROQ_API_KEY" in str(e):
            pytest.skip("GROQ_API_KEY not set")
        else:
            raise


def test_repeating_answer():
    """Test handling of repeating/duplicate answers."""
    try:
        agent = InterviewerAgent(role="sales", persona="standard")
        # Simulate repeating the same answer
        answer1 = "I have 5 years of experience."
        response1 = agent.process_answer(answer1)
        
        answer2 = "I have 5 years of experience."  # Same answer
        response2 = agent.process_answer(answer2)
        
        # Should still generate a response
        assert len(response2) > 0
    except ValueError as e:
        if "GROQ_API_KEY" in str(e):
            pytest.skip("GROQ_API_KEY not set")
        else:
            raise


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

