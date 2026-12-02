from enum import Enum

from pydantic import BaseModel, Field


class IssueCategory(str, Enum):
    bug = "bug"
    feature = "feature"
    question = "question"
    other = "other"


class Priority(str, Enum):
    low = "low"
    medium = "medium"
    high = "high"


class IssueRequest(BaseModel):
    text: str = Field(..., min_length=10, description="Raw GitHub issue text")


class IssueResponse(BaseModel):
    category: IssueCategory
    priority: Priority
    summary: str = Field(..., min_length=1, max_length=240)
    confidence: float = Field(..., ge=0.0, le=1.0)
