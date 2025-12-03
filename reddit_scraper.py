import asyncio
import os
from typing import List, Dict
from datetime import datetime, timedelta

from aiolimiter import AsyncLimiter
from tenacity import retry, stop_after_attempt, wait_exponential
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import SystemMessage, HumanMessage
from dotenv import load_dotenv

from utils import scrape_with_firecrawl

load_dotenv()

# Rate limiter for Reddit scraping
reddit_limiter = AsyncLimiter(1, 5) # 1 request every 5 seconds

async def analyze_reddit_with_gemini(topic: str, markdown_content: str) -> str:
    """
    Analyzes Reddit markdown content using Gemini.
    """
    if not markdown_content:
        return "No Reddit discussions found."

    llm = ChatGoogleGenerativeAI(
        model="gemini-2.5-flash",
        google_api_key=os.getenv("GEMINI_API_KEY"),
        temperature=0.4
    )

    two_weeks_ago = (datetime.now() - timedelta(days=14)).strftime('%Y-%m-%d')

    system_prompt = f"""
    You are a Reddit analysis expert. Analyze the provided Markdown content from Reddit search results for the topic: '{topic}'.
    
    Constraints:
    1. Focus ONLY on posts/comments from after {two_weeks_ago}.
    2. Ignore older posts.
    
    Output a summary including:
    - Main discussion points.
    - Key opinions/sentiment (positive/negative).
    - Quote interesting comments anonymously.
    """

    try:
        response = await llm.ainvoke([
            SystemMessage(content=system_prompt),
            HumanMessage(content=f"REDDIT CONTENT (Markdown):\n\n{markdown_content[:25000]}")
        ])
        return response.content
    except Exception as e:
        return f"Error analyzing Reddit: {str(e)}"

@retry(
    stop=stop_after_attempt(3),
    wait=wait_exponential(multiplier=1, min=5, max=30)
)
async def scrape_reddit_topics(topics: List[str]) -> Dict[str, Dict]:
    """Process list of topics and return analysis results"""
    reddit_results = {}
    
    for topic in topics:
        async with reddit_limiter:
            try:
                # 1. Construct Search URL
                # Using specific sorting to get recent relevant results
                search_url = f"https://www.reddit.com/search/?q={topic}&t=month&sort=relevance"
                
                # 2. Scrape with Firecrawl
                print(f"Scraping Reddit for: {topic}")
                markdown_content = scrape_with_firecrawl(search_url)
                
                # 3. Analyze with Gemini
                summary = await analyze_reddit_with_gemini(topic, markdown_content)
                reddit_results[topic] = summary
                
            except Exception as e:
                print(f"Error scraping Reddit for {topic}: {e}")
                reddit_results[topic] = f"Error: {str(e)}"
            
            await asyncio.sleep(2) # Polite delay
            
    return reddit_results