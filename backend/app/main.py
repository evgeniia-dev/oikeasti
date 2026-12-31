from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.schemas import ClaimRequest, ClaimResponse


app = FastAPI(
    title="Oikeasti API",
    description="An AI-powered fact-checking and verification agent.",
    version="0.1.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"]
)


@app.get("/")
def root():
    return {
        "name": "Oikeasti API",
        "version": "0.1.0"
    }


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/verify", response_model=ClaimResponse)
def verify_claim(request: ClaimRequest):
    return ClaimResponse(
        claim=request.claim,
        language=request.language,
        status="received"
    )