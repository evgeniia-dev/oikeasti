import os

from datetime import datetime, timedelta, timezone

import httpx
from dotenv import load_dotenv

load_dotenv()

TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")
TAVILY_URL = "https://api.tavily.com/search"


async def search_evidence(
    query: str,
    temporal_category: str = "timeless",
) -> list[dict]:

    if not TAVILY_API_KEY:
        raise RuntimeError("Tavily API key is missing")

    headers = {
        "Authorization": f"Bearer {TAVILY_API_KEY}",
        "Content-Type": "application/json",
    }

    today = datetime.now(timezone.utc).date()

    payload = {
        "query": query,
        "search_depth": "basic",
        "max_results": 5,
        "include_answer": False,
        "include_raw_content": False,
        "include_published_date": True,
        "auto_parameters": False,
    }

    if temporal_category == "breaking":
        payload.update({
            "topic": "news",
            "start_date": (today - timedelta(days=7)).isoformat(),
            "filter_by_published_date": True,
        })

    elif temporal_category == "current":
        payload.update({
            "topic": "general",
            "start_date": (today - timedelta(days=90)).isoformat(),
            "filter_by_published_date": True,
        })

    else:
        payload["topic"] = "general"

    async with httpx.AsyncClient(timeout=30.0) as client:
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
            "published_date": result.get("published_date"),
        }
        for result in data["results"]
    ]