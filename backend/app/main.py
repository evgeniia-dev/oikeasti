import logging

import httpx

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import ValidationError

from app.assessment import generate_assessment
from app.investigation import investigate_claim
from app.schemas import ClaimRequest


logger = logging.getLogger(__name__)


app = FastAPI(
    title="Oikeasti API",
    description="An AI-powered fact-checking and verification agent.",
    version="0.3.0",
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "https://evgeniia-dev.github.io",
    ],
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)


@app.get("/")
def root():
    return {
        "name": "Oikeasti API",
        "version": app.version,
    }


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/verify")
async def verify_claim(request: ClaimRequest):

    try:
        result = await investigate_claim(request.claim)

    except httpx.TimeoutException:
        raise HTTPException(
            status_code=504,
            detail="The investigation timed out.",
        )

    except httpx.HTTPStatusError as error:
        if error.response.status_code == 429:
            raise HTTPException(
                status_code=429,
                detail="Service usage limit reached.",
            )

        raise HTTPException(
            status_code=502,
            detail="An external service returned an error.",
        )

    except httpx.RequestError:
        raise HTTPException(
            status_code=503,
            detail="An external service is unavailable.",
        )

    except (ValidationError, ValueError):
        raise HTTPException(
            status_code=502,
            detail="The AI response could not be validated.",
        )

    assessment = None

    try:
        generated_assessment = await generate_assessment(result)
        assessment = generated_assessment.model_dump()

    except Exception as error:
        logger.warning(
            "Assessment generation failed: %s",
            type(error).__name__,
        )

    return {
        "claim": request.claim,
        "language": request.language,
        "status": result["status"],
        "analysis": result["analysis"],
        "decision": result["decision"],
        "assessment": assessment,
        "sources": [
            {
                "title": source["title"],
                "url": source["url"],
                "published_date": source.get("published_date"),
                "freshness": source.get("freshness"),
                "evaluation": source["evaluation"],
            }
            for source in result["evidence"]
        ],
        "independence": result["independence"],
        "searches": result["searches"],
        "search_plans": result["search_plans"],
        "rejected_sources": result["rejected_sources"],
    }