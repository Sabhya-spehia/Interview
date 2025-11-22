"""
Streamlit frontend for Interview Practice Partner.
Provides chat UI, role/persona selection, and feedback display.
"""

import streamlit as st
import requests
import json
from typing import Dict, List, Optional

# Backend API URL - Use environment variable for production, fallback to localhost for development
import os
API_URL = os.getenv("API_URL", "http://localhost:8000")

# Page configuration
st.set_page_config(
    page_title="Interview Practice Partner",
    page_icon="💼",
    layout="wide"
)

# Initialize session state
if "session_id" not in st.session_state:
    st.session_state.session_id = None
if "conversation" not in st.session_state:
    st.session_state.conversation = []
if "role" not in st.session_state:
    st.session_state.role = None
if "persona" not in st.session_state:
    st.session_state.persona = None
if "feedback" not in st.session_state:
    st.session_state.feedback = None
if "interview_started" not in st.session_state:
    st.session_state.interview_started = False


def check_backend_health():
    """Check if backend is running."""
    try:
        response = requests.get(f"{API_URL}/health", timeout=2)
        return response.status_code == 200
    except:
        return False


def start_interview(role: str, persona: str):
    """Start a new interview session."""
    try:
        response = requests.post(
            f"{API_URL}/start",
            json={"role": role, "persona": persona},
            timeout=30
        )
        if response.status_code == 200:
            data = response.json()
            st.session_state.session_id = data["session_id"]
            st.session_state.conversation = [
                {"role": "assistant", "content": data["question"]}
            ]
            st.session_state.role = role
            st.session_state.persona = persona
            st.session_state.interview_started = True
            st.session_state.feedback = None
            return True
        else:
            st.error(f"Error starting interview: {response.text}")
            return False
    except Exception as e:
        st.error(f"Failed to connect to backend: {str(e)}")
        return False


def submit_answer(answer: str):
    """Submit an answer and get the next question."""
    if not st.session_state.session_id:
        st.error("No active session. Please start an interview first.")
        return
    
    try:
        response = requests.post(
            f"{API_URL}/answer",
            json={
                "session_id": st.session_state.session_id,
                "answer": answer
            },
            timeout=30
        )
        if response.status_code == 200:
            data = response.json()
            st.session_state.conversation = data["conversation"]
            return True
        else:
            st.error(f"Error submitting answer: {response.text}")
            return False
    except Exception as e:
        st.error(f"Failed to submit answer: {str(e)}")
        return False


def finish_interview():
    """Finish the interview and get feedback."""
    if not st.session_state.session_id:
        st.error("No active session.")
        return
    
    try:
        response = requests.post(
            f"{API_URL}/finish/{st.session_state.session_id}",
            timeout=60
        )
        if response.status_code == 200:
            data = response.json()
            st.session_state.feedback = data["feedback"]
            st.session_state.interview_started = False
            return True
        else:
            st.error(f"Error finishing interview: {response.text}")
            return False
    except Exception as e:
        st.error(f"Failed to finish interview: {str(e)}")
        return False


# Main UI
st.title("💼 Interview Practice Partner")
st.markdown("Practice your interview skills with AI-powered mock interviews")

# Check backend health
if not check_backend_health():
    st.error("⚠️ Backend server is not running. Please start it with: `uvicorn app:app --reload`")
    st.stop()

# Sidebar for configuration
with st.sidebar:
    st.header("⚙️ Interview Settings")
    
    if not st.session_state.interview_started:
        # Role selection
        role = st.selectbox(
            "Select Role",
            ["software_engineer", "sales", "retail"],
            format_func=lambda x: {
                "software_engineer": "Software Engineer",
                "sales": "Sales Executive",
                "retail": "Retail Associate"
            }.get(x, x)
        )
        
        # Persona selection
        persona = st.selectbox(
            "Select Interviewer Persona",
            ["standard", "confused", "efficient", "chatty"],
            format_func=lambda x: {
                "standard": "Standard",
                "confused": "Confused (Simpler questions)",
                "efficient": "Efficient (Direct & concise)",
                "chatty": "Chatty (Conversational)"
            }.get(x, x)
        )
        
        # Start interview button
        if st.button("🚀 Start Interview", type="primary", use_container_width=True):
            with st.spinner("Starting interview..."):
                if start_interview(role, persona):
                    st.rerun()
    
    else:
        st.info("Interview in progress")
        st.write(f"**Role:** {st.session_state.role.replace('_', ' ').title()}")
        st.write(f"**Persona:** {st.session_state.persona.title()}")
        
        if st.button("🛑 End Interview", use_container_width=True):
            with st.spinner("Generating feedback..."):
                if finish_interview():
                    st.rerun()

# Main content area
if st.session_state.feedback:
    # Show feedback
    st.header("📊 Interview Feedback")
    
    feedback = st.session_state.feedback
    
    # Summary
    st.subheader("Summary")
    st.write(feedback.get("summary", "No summary available"))
    
    # Scores
    st.subheader("Scores")
    scores = feedback.get("scores", {})
    col1, col2, col3 = st.columns(3)
    
    with col1:
        comm_score = scores.get("communication", 5)
        st.metric("Communication", f"{comm_score}/10")
        st.progress(comm_score / 10)
    
    with col2:
        struct_score = scores.get("structure", 5)
        st.metric("Structure", f"{struct_score}/10")
        st.progress(struct_score / 10)
    
    with col3:
        tech_score = scores.get("technical", 5)
        st.metric("Technical", f"{tech_score}/10")
        st.progress(tech_score / 10)
    
    # Suggestions
    st.subheader("💡 Suggestions for Improvement")
    suggestions = feedback.get("suggestions", [])
    for i, suggestion in enumerate(suggestions, 1):
        st.write(f"{i}. {suggestion}")
    
    # Practice prompt
    st.subheader("🎯 Practice Prompt")
    practice_prompt = feedback.get("practice_prompt", "")
    st.info(practice_prompt)
    
    # Option to start new interview
    if st.button("🔄 Start New Interview", type="primary"):
        st.session_state.session_id = None
        st.session_state.conversation = []
        st.session_state.role = None
        st.session_state.persona = None
        st.session_state.feedback = None
        st.session_state.interview_started = False
        st.rerun()

elif st.session_state.interview_started:
    # Chat interface
    st.header("💬 Interview Chat")
    
    # Display conversation
    chat_container = st.container()
    with chat_container:
        for msg in st.session_state.conversation:
            if msg["role"] == "assistant":
                with st.chat_message("assistant"):
                    st.write(msg["content"])
            else:
                with st.chat_message("user"):
                    st.write(msg["content"])
    
    # Answer input
    st.markdown("---")
    st.subheader("Your Answer")
    
    # Regular answer input
    answer = st.text_area(
        "Type your answer here:",
        height=150,
        key="answer_input",
        placeholder="Enter your answer to the interviewer's question..."
    )
    
    col1, col2, col3 = st.columns([2, 1, 1])
    
    with col1:
        if st.button("📤 Send Answer", type="primary", use_container_width=True):
            if answer.strip():
                with st.spinner("Processing your answer..."):
                    if submit_answer(answer.strip()):
                        st.rerun()
            else:
                st.warning("Please enter an answer before submitting.")
    
    with col2:
        if st.button("🏁 Finish Interview", use_container_width=True):
            with st.spinner("Generating feedback..."):
                if finish_interview():
                    st.rerun()
    
    # Edge case buttons
    st.markdown("### Edge Case Testing")
    st.caption("Test how the system handles different scenarios")
    
    edge_col1, edge_col2, edge_col3 = st.columns(3)
    
    with edge_col1:
        if st.button("🔘 Empty Answer", use_container_width=True):
            with st.spinner("Submitting empty answer..."):
                if submit_answer(""):
                    st.rerun()
    
    with edge_col2:
        if st.button("🗣️ Rambling Answer", use_container_width=True):
            rambling = "Well, you know, I think that's a really interesting question and I've been thinking about this a lot, you know, and there are so many different ways to approach this, I mean, when I was working on this project, which was actually quite a while ago now, maybe like two years ago or something, but anyway, the thing is that we had this really complex problem, and I'm not sure if I'm explaining this right, but basically what happened was that we needed to solve this issue, and there were multiple stakeholders involved, and each one had their own opinion about how things should be done, and it was really challenging to get everyone on the same page, you know what I mean? So we had to have a lot of meetings, and discussions, and it took a while to figure out the best approach, but eventually we came up with a solution that worked for everyone, and I think that's probably the most important thing, right? Making sure everyone is happy with the outcome."
            with st.spinner("Submitting rambling answer..."):
                if submit_answer(rambling):
                    st.rerun()
    
    with edge_col3:
        if st.button("⚠️ Abusive Answer", use_container_width=True):
            abusive = "This is a stupid question and I hate these kinds of interviews. You're an idiot for asking this."
            with st.spinner("Submitting abusive answer..."):
                if submit_answer(abusive):
                    st.rerun()

else:
    # Welcome screen
    st.header("Welcome! 👋")
    st.markdown("""
    ### Get started with your mock interview:
    
    1. **Select your role** - Choose from Software Engineer, Sales Executive, or Retail Associate
    2. **Choose interviewer persona** - Pick how you want the interviewer to behave:
       - **Standard**: Balanced, professional interview
       - **Confused**: Simpler questions with guidance
       - **Efficient**: Direct, concise questions
       - **Chatty**: Conversational, allows elaboration
    3. **Click "Start Interview"** to begin
    
    ### Features:
    - 🤖 AI-powered interview questions
    - 📝 Real-time conversation
    - 📊 Detailed feedback after completion
    - 🧪 Edge case testing buttons
    
    ### Tips:
    - Be specific and use examples (STAR method)
    - Structure your answers clearly
    - Practice explaining technical concepts simply
    """)
    
    # Show example roles
    with st.expander("📋 Available Roles"):
        st.markdown("""
        **Software Engineer**
        - Technical skills and problem-solving
        - System design and architecture
        - Code quality and best practices
        
        **Sales Executive**
        - Customer relationship management
        - Handling objections
        - Closing techniques
        
        **Retail Associate**
        - Customer service excellence
        - Product knowledge
        - Handling difficult situations
        """)

