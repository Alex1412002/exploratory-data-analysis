from pydantic import BaseModel
from typing import List, Dict, Any, Optional


class FeedbackItem(BaseModel):
    pattern: Dict[str, Any]
    feedback: str  # "like" or "dislike"


class SamplingRequest(BaseModel):
    bucket_name: str
    file_path: str
    feedback: List[FeedbackItem]
    k: int = 50
    strategy: str = "composite"  # scoring strategy


class SamplingResponse(BaseModel):
    success: bool
    patterns: List[Dict[str, Any]]
    message: str
