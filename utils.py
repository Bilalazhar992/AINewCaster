from urllib.parse import quote_plus
from dotenv import load_dotenv
import os
from fastapi import FastAPI, HTTPException
from datetime import datetime
from pathlib import Path

# --- New Imports ---
from firecrawl import FirecrawlApp
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import SystemMessage, HumanMessage

# --- Audio Imports ---
from elevenlabs.client import ElevenLabs
from gtts import gTTS

# --- Fallback Scraping Imports ---
import requests
from bs4 import BeautifulSoup

load_dotenv()

# Initialize Firecrawl App
# Ensure FIRECRAWL_API_KEY is in your .env file
firecrawl_app = FirecrawlApp(api_key=os.getenv('FIRECRAWL_API_KEY'))

class MCPOverloadedError(Exception):
    """Custom exception for MCP service overloads"""
    pass

def basic_web_scraper(url: str) -> str:
    """
    Fallback web scraper using requests and BeautifulSoup.
    Used when Firecrawl blocks or doesn't support a website.
    """
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.content, 'lxml')
        
        # Remove script and style elements
        for script in soup(["script", "style", "nav", "header", "footer"]):
            script.decompose()
        
        # Get text content
        text = soup.get_text(separator='\n', strip=True)
        
        # Clean up excessive whitespace
        lines = (line.strip() for line in text.splitlines())
        chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
        text = '\n'.join(chunk for chunk in chunks if chunk)
        
        return text
    except Exception as e:
        print(f"Basic scraper error: {e}")
        return ""

def generate_valid_news_url(keyword: str) -> str:
    """
    Generate a Google News search URL for a keyword
    """
    q = quote_plus(keyword)
    # tbs=sbd:1 sorts by date to get latest news
    return f"https://news.google.com/search?q={q}&tbs=sbd:1"

def generate_news_urls_to_scrape(list_of_keywords):
    valid_urls_dict = {}
    for keyword in list_of_keywords:
        valid_urls_dict[keyword] = generate_valid_news_url(keyword)
    return valid_urls_dict

def scrape_with_firecrawl(url: str) -> str:
    """
    Scrape a URL using Firecrawl with automatic fallback to basic scraper.
    Returns clean text/markdown content.
    """
    try:
        # Try Firecrawl first
        scrape_result = firecrawl_app.scrape(url, formats=['markdown'])
        # Handle different possible response structures
        if isinstance(scrape_result, dict):
            content = scrape_result.get('markdown', scrape_result.get('content', ''))
        elif hasattr(scrape_result, 'markdown'):
            content = scrape_result.markdown
        elif hasattr(scrape_result, 'content'):
            content = scrape_result.content
        else:
            content = str(scrape_result)
        
        # If we got content, return it
        if content and len(content.strip()) > 50:
            return content
        else:
            raise Exception("Empty or insufficient content from Firecrawl")
            
    except Exception as e:
        print(f"Firecrawl Scraping Error: {e}")
        print(f"Falling back to basic scraper for {url}")
        
        # Fallback to basic scraper
        content = basic_web_scraper(url)
        if content and len(content.strip()) > 50:
            return content
        else:
            raise HTTPException(status_code=500, detail=f"Both Firecrawl and fallback scraper failed for {url}")



def generate_broadcast_news(api_key, news_data, reddit_data, topics):
    """
    Generates a news script using Google Gemini (replacing Claude).
    """
    system_prompt = """
    You are broadcast_news_writer, a professional virtual news reporter. Generate natural, TTS-ready news reports using available sources.

    For each topic, STRUCTURE BASED ON AVAILABLE DATA:
    1. If news exists: "According to official reports..." + summary
    2. If Reddit exists: "Online discussions on Reddit reveal..." + summary
    3. If both exist: Present news first, then Reddit reactions
    4. If neither exists: Skip the topic

    Formatting rules:
    - ALWAYS start directly with the content, NO INTRODUCTIONS.
    - Keep audio length 60-120 seconds per topic.
    - Use natural speech transitions.
    - Maintain neutral tone but highlight key sentiments.
    - End with "To wrap up this segment..." summary.
    - Do NOT use Markdown formatting (bold, italics) in the final output, as it is for TTS.
    """

    try:
        topic_blocks = []
        for topic in topics:
            # Safely get content
            news_content = news_data.get(topic, "") if news_data else ""
            reddit_content = reddit_data.get(topic, "") if reddit_data else ""
            
            context = []
            if news_content:
                context.append(f"OFFICIAL NEWS CONTENT (Markdown):\n{news_content}")
            if reddit_content:
                context.append(f"REDDIT DISCUSSION CONTENT:\n{reddit_content}")
            
            if context:
                topic_blocks.append(
                    f"TOPIC: {topic}\n\n" +
                    "\n\n".join(context)
                )

        if not topic_blocks:
            return "No significant news found for these topics."

        user_prompt = (
            "Create broadcast segments for these topics using available sources:\n\n" +
            "\n\n--- NEW TOPIC ---\n\n".join(topic_blocks)
        )

        # Switched to Gemini 1.5 Flash (Fast & Efficient)
        llm = ChatGoogleGenerativeAI(
            model="gemini-2.5-flash",
            google_api_key=api_key,
            temperature=0.3,
            max_tokens=4000,
        )

        response = llm.invoke([
            SystemMessage(content=system_prompt),
            HumanMessage(content=user_prompt)
        ])

        return response.content

    except Exception as e:
        print(f"LLM Generation Error: {e}")
        raise e

def text_to_audio_elevenlabs_sdk(
    text: str,
    voice_id: str = "JBFqnCBsd6RMkjVDRZzb",
    model_id: str = "eleven_multilingual_v2",
    output_format: str = "mp3_44100_128",
    output_dir: str = "audio",
    api_key: str = None
) -> str:
    """
    Converts text to speech using ElevenLabs SDK with automatic gTTS fallback.
    """
    try:
        api_key = api_key or os.getenv("ELEVEN_API_KEY")
        if not api_key:
            # Fallback/Log or raise
            print("Warning: No ElevenLabs Key found. Using gTTS fallback.")
            return tts_to_audio(text)

        client = ElevenLabs(api_key=api_key)

        audio_stream = client.text_to_speech.convert(
            text=text,
            voice_id=voice_id,
            model_id=model_id,
            output_format=output_format
        )

        os.makedirs(output_dir, exist_ok=True)
        filename = f"tts_{datetime.now().strftime('%Y%m%d_%H%M%S')}.mp3"
        filepath = os.path.join(output_dir, filename)

        # Consume the generator to save the file
        with open(filepath, "wb") as f:
            for chunk in audio_stream:
                f.write(chunk)

        return filepath

    except Exception as e:
        print(f"ElevenLabs Error: {e}")
        print("Falling back to gTTS for audio generation...")
        return tts_to_audio(text)

AUDIO_DIR = Path("audio")
AUDIO_DIR.mkdir(exist_ok=True)

def tts_to_audio(text: str, language: str = 'en') -> str:
    """
    Free fallback using gTTS (Google Text-to-Speech)
    """
    try:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = AUDIO_DIR / f"tts_{timestamp}.mp3"
        
        tts = gTTS(text=text, lang=language, slow=False)
        tts.save(str(filename))
        
        return str(filename)
    except Exception as e:
        print(f"gTTS Error: {str(e)}")
        return None