from pydantic import BaseModel

from .base import BaseFileRequest


class FeedbackItem(BaseModel):
    pattern: dict[str]
    feedback: str  # "like" or "dislike"


class SamplingRequest(BaseFileRequest):
    bucket_name: str
    file_path: str
    feedback: list[FeedbackItem]
    k: int = 50
    strategy: str = "composite"  # scoring strategy


class SamplingResponse(BaseModel):
    success: bool
    patterns: list[dict[str]]
    message: str
