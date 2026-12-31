import os
import re

import httpx
from dotenv import load_dotenv

load_dotenv()

ACCOUNT_ID = os.getenv("CLOUDFLARE_ACCOUNT_ID")
API_TOKEN = os.getenv("CLOUDFLARE_API_TOKEN")

MODEL = "@cf/meta/llama-3.3-70b-instruct-fp8-fast"

API_URL = (
    f"https://api.cloudflare.com/client/v4/accounts/"
    f"{ACCOUNT_ID}/ai/run/{MODEL}"
)


def clean_response(response: str | dict) -> str | dict:
    if isinstance(response, dict):
        return response

    if not isinstance(response, str):
        raise ValueError("Unexpected AI response format")

    response = response.strip()

    match = re.fullmatch(
        r"```(?:json)?\s*(.*?)\s*```",
        response,
        flags=re.DOTALL | re.IGNORECASE,
    )

    if match:
        return match.group(1).strip()

    return response


async def generate_response(
    system_prompt: str,
    user_prompt: str,
    max_tokens: int = 500,
) -> str | dict:

    if not ACCOUNT_ID or not API_TOKEN:
        raise RuntimeError("Cloudflare credentials are missing")

    headers = {
        "Authorization": f"Bearer {API_TOKEN}",
        "Content-Type": "application/json",
    }

    payload = {
        "messages": [
            {
                "role": "system",
                "content": system_prompt,
            },
            {
                "role": "user",
                "content": user_prompt,
            },
        ],
        "temperature": 0.1,
        "max_tokens": max_tokens,
    }

    async with httpx.AsyncClient(timeout=60.0) as client:
        response = await client.post(
            API_URL,
            headers=headers,
            json=payload,
        )

        response.raise_for_status()
        data = response.json()

    if not data.get("success"):
        raise RuntimeError("AI generation failed")

    return clean_response(data["result"]["response"])