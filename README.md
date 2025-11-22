# Interview Practice Partner

A production-ready full-stack AI-powered interview practice application. Practice mock interviews for different roles with adaptive AI interviewers that adjust their style based on your selected persona.

## 🚀 Features

- **Role-Specific Interviews**: Practice for Software Engineer, Sales Executive, or Retail Associate positions
- **Adaptive Personas**: Choose from Standard, Confused, Efficient, or Chatty interviewer styles
- **AI-Powered Questions**: Dynamic follow-up questions based on your answers using Groq LLaMA 3
- **Detailed Feedback**: Comprehensive feedback report with scores and improvement suggestions
- **Edge Case Handling**: Robust handling of empty answers, rambling responses, and inappropriate content
- **Modern UI**: Clean Streamlit chat interface with real-time conversation

## 📋 Tech Stack

### Frontend
- **Streamlit**: Chat UI with role/persona selection
- Real-time conversation display
- Feedback visualization

### Backend
- **FastAPI**: RESTful API with session management
- **LangChain**: Conversation memory and chain management
- **Groq LLaMA 3**: AI model for question generation and feedback

### AI Engine
- **LangChain**: Conversation logic and memory
- **Groq LLaMA 3** (llama3-70b-8192): Interview questions and feedback
- **gTTS**: Text-to-speech (optional)
- **Whisper**: Speech-to-text (optional)

## 🏗️ Architecture

```
interview-agent/
│── app.py                # FastAPI backend server
│── streamlit_app.py      # Streamlit frontend UI
│── agents/
│     ├── interviewer.py  # Main interview agent with LangChain
│     ├── followup.py     # Follow-up question generator
│     ├── feedback.py     # Feedback report generator
│── roles/
│     ├── software_engineer.json  # Role configuration
│     ├── sales.json              # Role configuration
│     ├── retail.json             # Role configuration
│── voice/
│     ├── whisper_stt.py  # Speech-to-text (optional)
│     ├── gtts_tts.py     # Text-to-speech (optional)
│── tests/
│     ├── backend_tests.py    # API endpoint tests
│     ├── persona_tests.py    # Persona behavior tests
│     ├── edge_case_tests.py  # Edge case handling tests
│── requirements.txt
│── README.md
```

## 🛠️ Setup Instructions

### Prerequisites

- Python 3.8 or higher
- Groq API key ([Get one here](https://console.groq.com/))

### Installation

1. **Clone or navigate to the project directory:**
   ```bash
   cd "Interview Practice Partner"
   ```

2. **Create a virtual environment (recommended):**
   ```bash
   python -m venv venv
   
   # On Windows:
   venv\Scripts\activate
   
   # On macOS/Linux:
   source venv/bin/activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables:**
   
   Create a `.env` file in the project root:
   ```env
   GROQ_API_KEY=your_groq_api_key_here
   ```
   
   Or export it in your shell:
   ```bash
   # Windows PowerShell:
   $env:GROQ_API_KEY="your_groq_api_key_here"
   
   # macOS/Linux:
   export GROQ_API_KEY="your_groq_api_key_here"
   ```

## 🚀 Running the Application

### Start the Backend Server

Open a terminal and run:
```bash
uvicorn app:app --reload
```

The API will be available at `http://localhost:8000`

You can test it by visiting:
- Health check: `http://localhost:8000/health`
- API docs: `http://localhost:8000/docs`

### Start the Streamlit Frontend

Open a **new terminal** (keep the backend running) and run:
```bash
streamlit run streamlit_app.py
```

The UI will open in your browser at `http://localhost:8501`

## 📖 How to Use

1. **Select Role**: Choose from Software Engineer, Sales Executive, or Retail Associate
2. **Choose Persona**: 
   - **Standard**: Balanced, professional interview
   - **Confused**: Simpler questions with guidance and examples
   - **Efficient**: Direct, concise, outcome-focused questions
   - **Chatty**: Conversational, allows elaboration but gently redirects
3. **Click "Start Interview"**: The AI will ask the first question
4. **Answer Questions**: Type your responses and click "Send Answer"
5. **Finish Interview**: Click "Finish Interview" to get detailed feedback
6. **Review Feedback**: See scores, suggestions, and practice prompts

## 🎯 Design Decisions

### Persona Adaptation

Each persona modifies the interviewer's behavior:

- **Confused**: 
  - Asks simpler, more guided questions
  - Provides examples or hints when answers are unclear
  - Breaks complex questions into smaller parts
  - More patient and encouraging tone

- **Efficient**:
  - Direct, concise questions
  - Focuses on outcomes and results
  - Keeps questions short and to the point
  - Avoids unnecessary elaboration

- **Chatty**:
  - Allows candidate to elaborate
  - Shows interest in stories
  - Gently redirects if off-topic
  - Maintains conversational but focused tone

- **Standard**:
  - Balanced, professional interview style
  - Neutral, supportive tone
  - Normal interview flow

### Edge Case Handling

The system robustly handles various edge cases:

1. **Empty Answers**:
   - Detects empty or whitespace-only responses
   - Prompts user to provide an answer
   - Maintains professional tone

2. **Rambling Answers**:
   - Detects excessively long responses (>2000 chars)
   - Truncates for processing
   - Gently redirects to more focused follow-up

3. **Abusive/Offensive Content**:
   - Keyword-based detection (in production, use proper content moderation API)
   - Redirects to professional tone
   - Maintains interview flow

4. **Repeating Answers**:
   - LangChain memory tracks conversation
   - Follow-up questions adapt to avoid repetition
   - Encourages new examples or perspectives

5. **Off-Topic Answers**:
   - Persona-aware redirection
   - Gently guides back to relevant topics
   - Maintains engagement

### Session Management

- Sessions stored in-memory (FastAPI app state)
- Each session has unique UUID
- Conversation history maintained via LangChain memory
- In production, use Redis or database for persistence

### Feedback Generation

Feedback includes:
- **Summary**: 2-3 sentence overall assessment
- **Scores**: 1-10 ratings for Communication, Structure, Technical
- **Suggestions**: Specific, actionable improvement points
- **Practice Prompt**: Single sentence prompt for continued practice

## 🧪 Testing

Run tests with pytest:

```bash
# Install pytest if not already installed
pip install pytest

# Run all tests
pytest tests/

# Run specific test file
pytest tests/backend_tests.py -v

# Run with coverage
pytest tests/ --cov=agents --cov=app
```

## 🚢 Deployment

### Backend (FastAPI) - Render

1. Create a new Web Service on Render
2. Connect your GitHub repository
3. Build command: `pip install -r requirements.txt`
4. Start command: `uvicorn app:app --host 0.0.0.0 --port $PORT`
5. Add environment variable: `GROQ_API_KEY` in Render dashboard

### Frontend (Streamlit) - Streamlit Cloud

1. Push code to GitHub
2. Go to [Streamlit Cloud](https://streamlit.io/cloud)
3. Connect your repository
4. Set main file: `streamlit_app.py`
5. Add environment variable: `GROQ_API_KEY`
6. Update `API_URL` in `streamlit_app.py` to your Render backend URL

### Environment Variables for Production

- `GROQ_API_KEY`: Your Groq API key
- `API_URL`: Backend API URL (for Streamlit frontend)

## 📝 API Endpoints

### `GET /health`
Health check endpoint.

**Response:**
```json
{
  "status": "healthy",
  "service": "interview-practice-partner"
}
```

### `POST /start`
Start a new interview session.

**Request:**
```json
{
  "role": "software_engineer",
  "persona": "standard"
}
```

**Response:**
```json
{
  "session_id": "uuid-here",
  "question": "Opening question...",
  "role": "software_engineer",
  "persona": "standard"
}
```

### `POST /answer`
Submit an answer and get the next question.

**Request:**
```json
{
  "session_id": "uuid-here",
  "answer": "Your answer here..."
}
```

**Response:**
```json
{
  "session_id": "uuid-here",
  "question": "Follow-up question...",
  "conversation": [...]
}
```

### `POST /finish/{session_id}`
Finish interview and get feedback.

**Response:**
```json
{
  "session_id": "uuid-here",
  "feedback": {
    "summary": "Overall assessment...",
    "scores": {
      "communication": 8,
      "structure": 7,
      "technical": 9
    },
    "suggestions": [
      "Improvement point 1",
      "Improvement point 2"
    ],
    "practice_prompt": "Practice prompt here..."
  }
}
```

### `GET /session/{session_id}`
Get session details and conversation history.

## 🔧 Troubleshooting

### Backend won't start
- Check that `GROQ_API_KEY` is set
- Ensure port 8000 is not in use
- Check Python version (3.8+)

### Streamlit can't connect to backend
- Verify backend is running on `http://localhost:8000`
- Check `API_URL` in `streamlit_app.py`
- Test backend health: `http://localhost:8000/health`

### API errors
- Verify Groq API key is valid
- Check API rate limits
- Review error messages in terminal

### Import errors
- Ensure all dependencies are installed: `pip install -r requirements.txt`
- Check virtual environment is activated
- Verify Python path includes project directory

## 📄 License

This project is open source and available for educational purposes.

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## 📧 Support

For issues or questions, please open an issue on the repository.

---

**Built with ❤️ using FastAPI, Streamlit, LangChain, and Groq LLaMA 3**

