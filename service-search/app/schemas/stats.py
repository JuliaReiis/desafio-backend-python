from pydantic import BaseModel
from typing import Dict, List


class TermFrequency(BaseModel):
    """Schema for term frequency."""
    term: str
    frequency: int


class StatsResponse(BaseModel):
    """Schema for statistics response."""
    total_documents: int
    total_unique_terms: int
    most_common_terms: List[TermFrequency]

