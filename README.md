# 🎙️ AI News Collector & Audio Generator

An intelligent news aggregation and audio generation system that scrapes news from multiple sources (Google News & Reddit), analyzes them using Google Gemini AI, and converts the summaries into audio broadcasts using ElevenLabs or gTTS as fallback.

## 🌟 Features

- **Multi-Source News Aggregation**: Scrapes from Google News and Reddit
- **AI-Powered Analysis**: Uses Google Gemini to generate concise, broadcast-ready news summaries
- **Text-to-Speech**: Converts news summaries into high-quality audio files
- **Robust Fallback System**: 
  - Automatic fallback to BeautifulSoup scraper when Firecrawl blocks websites
  - Automatic fallback to gTTS when ElevenLabs API fails
- **Interactive Web UI**: Streamlit-based frontend for easy topic selection
- **FastAPI Backend**: High-performance async API for news processing

## 🏗️ Architecture

```
┌─────────────────┐
│  Streamlit UI   │
│  (frontend.py)  │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│   FastAPI       │
│  (backend.py)   │
└────────┬────────┘
         │
    ┌────┴────┐
    ▼         ▼
┌─────────┐ ┌──────────────┐
│  News   │ │   Reddit     │
│ Scraper │ │   Scraper    │
└────┬────┘ └──────┬───────┘
     │             │
     └──────┬──────┘
            ▼
    ┌───────────────┐
    │  Firecrawl    │◄──── Fallback to BeautifulSoup
    │  (Web Scraper)│      if site blocked
    └───────┬───────┘
            ▼
    ┌───────────────┐
    │  Gemini AI    │
    │  (Analysis)   │
    └───────┬───────┘
            ▼
    ┌───────────────┐
    │  ElevenLabs   │◄──── Fallback to gTTS
    │  (TTS Audio)  │      if API fails
    └───────────────┘
```

## 🔧 Technology Stack

### Core Technologies
- **Python 3.14+**
- **FastAPI** - High-performance web framework
- **Streamlit** - Interactive web UI
- **Google Gemini** - AI language model for news analysis
- **Firecrawl** - Primary web scraping service
- **ElevenLabs** - Premium text-to-speech API

### Fallback Technologies
- **BeautifulSoup4 + Requests** - Fallback web scraper for blocked sites
- **gTTS (Google Text-to-Speech)** - Free fallback TTS service

### Additional Libraries
- **LangChain** - LLM integration framework
- **aiolimiter** - Async rate limiting
- **tenacity** - Retry logic with exponential backoff

## 📋 Prerequisites

- Python 3.14 or higher
- Anaconda/Miniconda (recommended)
- API Keys:
  - Google Gemini API Key
  - Firecrawl API Key
  - ElevenLabs API Key (optional - uses gTTS fallback if unavailable)

## 🚀 Installation

### 1. Clone the Repository

```bash
git clone https://github.com/yourusername/ai-news-collector.git
cd ai-news-collector
```

### 2. Create Conda Environment

```bash
conda create -n AINewsCollector python=3.14
conda activate AINewsCollector
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Environment Configuration

Create a `.env` file in the root directory with your API keys:

```env
GEMINI_API_KEY=your_gemini_api_key_here
FIRECRAWL_API_KEY=your_firecrawl_api_key_here
ELEVEN_API_KEY=your_elevenlabs_api_key_here
```

**⚠️ Important**: Never commit your `.env` file to version control!

## 🎯 Usage

### Running the Application

#### 1. Start the Backend Server

```bash
python backend.py
```

The FastAPI server will start on `http://localhost:1234`

#### 2. Launch the Frontend (New Terminal)

```bash
streamlit run frontend.py
```

The Streamlit UI will open in your browser at `http://localhost:8501`

### Using the Web Interface

1. **Select Data Source**: Choose from "News", "Reddit", or "Both" in the sidebar
2. **Add Topics**: Enter topics you want to analyze (e.g., "Artificial Intelligence", "Climate Change")
3. **Generate Summary**: Click the "Generate Summary" button
4. **Listen & Download**: Play the audio directly or download the MP3 file

## 🔄 Fallback Mechanisms

### 1. Web Scraping Fallback

**Primary**: Firecrawl API
- Professional web scraping service
- Returns clean markdown content
- Rate-limited and reliable

**Fallback**: BeautifulSoup + Requests
- Activates when Firecrawl blocks websites (Google News, Reddit)
- Uses standard HTTP requests with browser-like headers
- Extracts and cleans HTML content automatically

```python
# Automatic fallback in scrape_with_firecrawl()
try:
    content = firecrawl_app.scrape(url)
except Exception:
    print("Falling back to basic scraper...")
    content = basic_web_scraper(url)
```

### 2. Text-to-Speech Fallback

**Primary**: ElevenLabs API
- High-quality, natural-sounding voices
- Multiple language support
- Professional audio output

**Fallback**: gTTS (Google Text-to-Speech)
- Activates when ElevenLabs API fails (401 errors, rate limits)
- Free and unlimited
- Good quality, reliable service

```python
# Automatic fallback in text_to_audio_elevenlabs_sdk()
try:
    audio = elevenlabs_client.convert(text)
except Exception:
    print("Falling back to gTTS...")
    audio = tts_to_audio(text)
```

## 📁 Project Structure

```
AINewCollector/
├── backend.py              # FastAPI server & main endpoint
├── frontend.py             # Streamlit web interface
├── news_scraper.py         # Google News scraping logic
├── reddit_scraper.py       # Reddit scraping & analysis
├── utils.py                # Utility functions (scraping, TTS, LLM)
├── model.py                # Pydantic models for API requests
├── requirements.txt        # Python dependencies
├── .env                    # API keys (DO NOT COMMIT)
├── audio/                  # Generated audio files (auto-created)
└── README.md               # This file
```

## 🔑 API Keys Setup

### Getting Google Gemini API Key
1. Visit [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Create a new API key
3. Add to `.env` as `GEMINI_API_KEY`

### Getting Firecrawl API Key
1. Sign up at [Firecrawl](https://firecrawl.dev)
2. Navigate to API settings
3. Generate a new API key
4. Add to `.env` as `FIRECRAWL_API_KEY`

### Getting ElevenLabs API Key (Optional)
1. Sign up at [ElevenLabs](https://elevenlabs.io)
2. Go to Profile → API Keys
3. Create a new API key
4. Add to `.env` as `ELEVEN_API_KEY`

**Note**: If you skip ElevenLabs, the system will automatically use gTTS (free alternative)

## 🛠️ Configuration

### Rate Limiting

The application includes built-in rate limiting to avoid overwhelming APIs:

```python
# News scraping: 5 requests per second
news_rate_limiter = AsyncLimiter(5, 1)

# Reddit scraping: 1 request every 5 seconds
reddit_limiter = AsyncLimiter(1, 5)
```

### Retry Logic

Automatic retry with exponential backoff:

```python
@retry(
    stop=stop_after_attempt(3),
    wait=wait_exponential(multiplier=1, min=2, max=10)
)
```

## 🐛 Troubleshooting

### Common Issues

**1. "Firecrawl Scraping Error: Website Not Supported"**
- ✅ **Solution**: The system automatically falls back to BeautifulSoup scraper
- This is normal for sites like Google News and Reddit

**2. "ElevenLabs Error: 401 detected_unusual_activity"**
- ✅ **Solution**: System automatically uses gTTS fallback
- If you need ElevenLabs:
  - Disable VPN/proxy
  - Consider upgrading to paid plan
  - Ensure you haven't created multiple free accounts

**3. "Connection Error: Could not reach backend"**
- Check if backend is running on port 1234
- Verify firewall settings
- Try: `curl http://localhost:1234` to test connectivity

**4. Empty Audio or "No updates on this topic"**
- Check API keys are correctly set in `.env`
- Verify Gemini API has credits remaining
- Check terminal logs for detailed error messages

## 📊 API Endpoints

### POST `/generate-news-audio`

Generate audio summary for specified topics.

**Request Body**:
```json
{
  "topics": ["Artificial Intelligence", "Climate Change"],
  "source_type": "both"
}
```

**Response**: Audio file (MP3 format)

**Source Types**:
- `"news"` - Only Google News
- `"reddit"` - Only Reddit discussions
- `"both"` - Combined analysis from both sources

## 🎨 Customization

### Changing AI Model

Edit `utils.py` or scraper files:

```python
llm = ChatGoogleGenerativeAI(
    model="gemini-2.5-flash",  # Change model here
    temperature=0.3,           # Adjust creativity (0.0-1.0)
)
```

### Modifying Voice Settings

Edit `backend.py`:

```python
audio_path = text_to_audio_elevenlabs_sdk(
    text=news_summary,
    voice_id="JBFqnCBsd6RMkjVDRZzb",  # Change voice
    model_id="eleven_multilingual_v2",  # Change model
)
```


## 🙏 Acknowledgments

- **Google Gemini** for powerful AI analysis
- **Firecrawl** for professional web scraping
- **ElevenLabs** for high-quality text-to-speech
- **Streamlit** for the beautiful UI framework
- **FastAPI** for the robust backend framework

## 📧 Contact

For questions or support, please open an issue in the GitHub repository.

---

**Made with ❤️ using AI and Python**
