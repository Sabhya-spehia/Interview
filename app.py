"""
FastAPI backend for Interview Practice Partner.
Handles interview sessions, answers, and feedback generation.
"""

import os
import uuid
from typing import Dict, List, Optional
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dotenv import load_dotenv

from agents.interviewer import InterviewerAgent
from agents.feedback import FeedbackGenerator

# Load environment variables
load_dotenv()

app = FastAPI(title="Interview Practice Partner API", version="1.0.0")

# CORS middleware for Streamlit frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory session storage (in production, use Redis or database)
sessions: Dict[str, Dict] = {}


# Pydantic models for request/response
class StartInterviewRequest(BaseModel):
    role: str
    persona: str


class AnswerRequest(BaseModel):
    session_id: str
    answer: str


class InterviewSession(BaseModel):
    session_id: str
    role: str
    persona: str
    conversation: List[Dict[str, str]]


class FeedbackResponse(BaseModel):
    session_id: str
    feedback: Dict


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "service": "interview-practice-partner"}


@app.post("/start", response_model=Dict)
async def start_interview(request: StartInterviewRequest):
    """
    Start a new interview session.
    
    Args:
        request: Contains role and persona selection
        
    Returns:
        Session ID and opening question
    """
    # Validate role
    valid_roles = ["software_engineer", "sales", "retail"]
    if request.role not in valid_roles:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid role. Must be one of: {', '.join(valid_roles)}"
        )
    
    # Validate persona
    valid_personas = ["standard", "confused", "efficient", "chatty"]
    if request.persona not in valid_personas:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid persona. Must be one of: {', '.join(valid_personas)}"
        )
    
    # Check for API key
    if not os.getenv("GROQ_API_KEY"):
        raise HTTPException(
            status_code=500,
            detail="GROQ_API_KEY not configured. Please set it in your environment."
        )
    
    try:
        # Create new session
        session_id = str(uuid.uuid4())
        
        # Initialize interviewer agent
        interviewer = InterviewerAgent(role=request.role, persona=request.persona)
        
        # Get opening question
        opening_question = interviewer.start_interview()
        
        # Store session
        sessions[session_id] = {
            "session_id": session_id,
            "role": request.role,
            "persona": request.persona,
            "interviewer": interviewer,
            "conversation": [
                {"role": "assistant", "content": opening_question}
            ]
        }
        
        return {
            "session_id": session_id,
            "question": opening_question,
            "role": request.role,
            "persona": request.persona
        }
    
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error starting interview: {str(e)}")


@app.post("/answer", response_model=Dict)
async def submit_answer(request: AnswerRequest):
    """
    Submit an answer and get the next question.
    
    Args:
        request: Contains session_id and answer text
        
    Returns:
        Next question from interviewer
    """
    # Validate session exists
    if request.session_id not in sessions:
        raise HTTPException(status_code=404, detail="Session not found")
    
    session = sessions[request.session_id]
    interviewer: InterviewerAgent = session["interviewer"]
    
    try:
        # Process answer and get follow-up
        followup_question = interviewer.process_answer(request.answer)
        
        # Update conversation history
        session["conversation"].append({"role": "user", "content": request.answer})
        session["conversation"].append({"role": "assistant", "content": followup_question})
        
        return {
            "session_id": request.session_id,
            "question": followup_question,
            "conversation": session["conversation"]
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing answer: {str(e)}")


@app.post("/finish/{session_id}", response_model=FeedbackResponse)
async def finish_interview(session_id: str):
    """
    Finish the interview and generate feedback.
    
    Args:
        session_id: The interview session ID
        
    Returns:
        Detailed feedback report
    """
    # Validate session exists
    if session_id not in sessions:
        raise HTTPException(status_code=404, detail="Session not found")
    
    session = sessions[session_id]
    interviewer: InterviewerAgent = session["interviewer"]
    
    try:
        # Get conversation history
        conversation = session["conversation"]
        
        # Load role config for feedback
        import json
        role_file = f"roles/{session['role']}.json"
        with open(role_file, 'r') as f:
            role_config = json.load(f)
        
        # Generate feedback
        feedback_generator = FeedbackGenerator()
        feedback = feedback_generator.generate_feedback(
            conversation_history=conversation,
            role=session["role"],
            role_config=role_config
        )
        
        # Store feedback in session (optional: save to database)
        session["feedback"] = feedback
        
        return FeedbackResponse(
            session_id=session_id,
            feedback=feedback
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating feedback: {str(e)}")


@app.get("/session/{session_id}", response_model=InterviewSession)
async def get_session(session_id: str):
    """
    Get session details and conversation history.
    
    Args:
        session_id: The interview session ID
        
    Returns:
        Session information
    """
    if session_id not in sessions:
        raise HTTPException(status_code=404, detail="Session not found")
    
    session = sessions[session_id]
    return InterviewSession(
        session_id=session["session_id"],
        role=session["role"],
        persona=session["persona"],
        conversation=session["conversation"]
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

