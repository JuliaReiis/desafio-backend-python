from fastapi import APIRouter, Depends, HTTPException
from app.schemas.search import SearchRequest, SearchResponse, DocumentResult
from app.services.search_service import SearchService
from app.core.dependencies import get_search_service, get_current_user_from_token


router = APIRouter()


@router.post("/search", response_model=SearchResponse)
async def search_documents(
    search_request: SearchRequest,
    search_service: SearchService = Depends(get_search_service),
    current_user: dict = Depends(get_current_user_from_token)
):
    """
    Search jurisprudence documents using boolean queries.
    
    Requires authentication (valid JWT token).
    
    Boolean operators supported:
    - **AND**: Both terms must be present
    - **OR**: At least one term must be present  
    - **NOT**: Term must not be present
    
    Examples:
    - "contrato AND responsabilidade"
    - "trabalho OR emprego NOT recurso"
    - "dano moral"
    """
    try:
        results = await search_service.search(search_request.query)
        
        document_results = [
            DocumentResult(
                id=doc.id,
                content=doc.content,
                metadata=doc.metadata
            )
            for doc in results
        ]
        
        return SearchResponse(
            query=search_request.query,
            total_results=len(document_results),
            results=document_results
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Search error: {str(e)}")

