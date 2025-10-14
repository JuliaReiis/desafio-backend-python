from pydantic import BaseModel, Field
from typing import List, Dict, Any


class SearchRequest(BaseModel):
    """Schema for search request."""
    query: str = Field(..., min_length=1, max_length=500, description="Boolean search query")
    
    class Config:
        json_schema_extra = {
            "example": {
                "query": "contrato AND responsabilidade"
            }
        }


class DocumentResult(BaseModel):
    """Schema for document search result."""
    id: str
    content: str
    metadata: Dict[str, Any] = {}


class SearchResponse(BaseModel):
    """Schema for search response."""
    query: str
    total_results: int
    results: List[DocumentResult]

