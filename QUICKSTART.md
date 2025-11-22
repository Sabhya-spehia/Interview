# Quick Start Guide

## 🚀 Get Started in 3 Steps

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Set Your API Key
Create a `.env` file:
```env
GROQ_API_KEY=your_api_key_here
```

Or export it:
```bash
# Windows PowerShell
$env:GROQ_API_KEY="your_api_key_here"

# macOS/Linux
export GROQ_API_KEY="your_api_key_here"
```

### 3. Run the Application

**Terminal 1 - Backend:**
```bash
uvicorn app:app --reload
```

**Terminal 2 - Frontend:**
```bash
streamlit run streamlit_app.py
```

That's it! Open `http://localhost:8501` in your browser.

## 📝 Testing

Run tests:
```bash
pytest tests/ -v
```

## 🔧 Troubleshooting

**Backend won't start?**
- Check `GROQ_API_KEY` is set
- Ensure port 8000 is free

**Streamlit can't connect?**
- Make sure backend is running first
- Check `http://localhost:8000/health`

**Import errors?**
- Activate virtual environment
- Reinstall: `pip install -r requirements.txt`

