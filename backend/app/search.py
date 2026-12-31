import os

import httpx
from dotenv import load_dotenv

load_dotenv()

TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")
TAVILY_URL = "https://api.tavily.com/search"


async def search_evidence(query: str) -> list[dict]:
    if not TAVILY_API_KEY:
        raise RuntimeError("Tavily API key is missing")

    headers = {
        "Authorization": f"Bearer {TAVILY_API_KEY}",
        "Content-Type": "application/json",
    }

    payload = {
        "query": query,
        "search_depth": "basic",
        "max_results": 5,
        "include_answer": False,
        "include_raw_content": False,
        "auto_parameters": False,
    }

    async with httpx.AsyncClient(timeout=20.0) as client:
        response = await client.post(
            TAVILY_URL,
            headers=headers,
            json=payload,
        )

        response.raise_for_status()
        data = response.json()

    return [
        {
            "title": result["title"],
            "url": result["url"],
            "content": result["content"],
            "score": result["score"],
        }
        for result in data["results"]
    ]