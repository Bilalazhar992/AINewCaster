import asyncio
import os
from typing import Dict, List

from aiolimiter import AsyncLimiter
from tenacity import retry, stop_after_attempt, wait_exponential
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import SystemMessage, HumanMessage
from dotenv import load_dotenv

from utils import (
    generate_news_urls_to_scrape,
    scrape_with_firecrawl
)

load_dotenv()

class NewsScraper:
    _rate_limiter = AsyncLimiter(5, 1)  # 5 requests/second

    def __init__(self):
        self.llm = ChatGoogleGenerativeAI(
            model="gemini-2.5-flash",
            google_api_key=os.getenv("GEMINI_API_KEY"),
            temperature=0.3
        )

    async def _summarize_with_gemini(self, markdown_content: str) -> str:
        """
        Uses Gemini to extract key information from the scraped news markdown.
        """
        if not markdown_content:
            return "No content found to summarize."

        system_prompt = """
        You are a news analyst. You will be given the raw markdown content of a Google News search result or a news page.
        Your task is to:
        1. Identify the top 3-5 most relevant and recent headlines/stories from the text.
        2. Ignore navigation links, ads, and irrelevant footers.
        3. Summarize these stories into a cohesive news briefing script format.
        4. Keep it factual and concise.
        """

        try:
            response = await self.llm.ainvoke([
                SystemMessage(content=system_prompt),
                HumanMessage(content=f"Here is the scraped content:\n\n{markdown_content[:20000]}") # Limit context if needed
            ])
            return response.content
        except Exception as e:
            return f"Error summarizing news: {str(e)}"

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10)
    )
    async def scrape_news(self, topics: List[str]) -> Dict[str, str]:
        """Scrape and analyze news articles"""
        results = {}
        
        for topic in topics:
            async with self._rate_limiter:
                try:
                    # 1. Generate URL
                    urls = generate_news_urls_to_scrape([topic])
                    url = urls[topic]
                    
                    # 2. Scrape with Firecrawl (returns Markdown)
                    print(f"Scraping news for: {topic}")
                    markdown_content = scrape_with_firecrawl(url)
                    
                    # 3. Summarize with Gemini
                    summary = await self._summarize_with_gemini(markdown_content)
                    results[topic] = summary
                    
                except Exception as e:
                    print(f"Error processing topic {topic}: {e}")
                    results[topic] = f"Error: {str(e)}"
                
                await asyncio.sleep(1)  # Polite delay

        return results