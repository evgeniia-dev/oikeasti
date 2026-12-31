from typing import Literal
from pydantic import BaseModel, Field, ConfigDict


class ClaimRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    claim: str = Field(min_length=3, max_length=1000)
    language: Literal["en", "fi"] = "en"


class ClaimResponse(BaseModel):
    claim: str
    language: Literal["en", "fi"]
    status: str