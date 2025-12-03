# Quick Start Guide

## Fast Setup (5 minutes)

### 1. Install & Configure
```bash
# Clone and navigate
git clone https://github.com/yourusername/ai-news-collector.git
cd ai-news-collector

# Create environment
conda create -n AINewsCollector python=3.14
conda activate AINewsCollector

# Install packages
pip install -r requirements.txt

# Setup API keys
cp .env.example .env
# Edit .env and add your API keys
```

### 2. Run the Application
```bash
# Terminal 1: Start Backend
python backend.py

# Terminal 2: Start Frontend
streamlit run frontend.py
```

### 3. Use the App
1. Open browser: `http://localhost:8501`
2. Add a topic (e.g., "Artificial Intelligence")
3. Select source (News/Reddit/Both)
4. Click "Generate Summary"
5. Listen to your audio news!

## API Keys (Get Free Keys)

1. **Gemini** (Required): https://makersuite.google.com/app/apikey
2. **Firecrawl** (Required): https://firecrawl.dev
3. **ElevenLabs** (Optional): https://elevenlabs.io

## Need Help?

- **Check logs**: Look at terminal output for error messages
- **Verify .env**: Make sure API keys are correctly set
- **Test backend**: `curl http://localhost:1234` should work
- **Port in use?**: Change port in `backend.py` (line 78)

## Tips

✅ Use specific topics for better results
✅ "Both" sources gives more comprehensive news
✅ gTTS fallback is automatic - no setup needed
✅ First run might be slower (model loading)
