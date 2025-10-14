from fastapi import APIRouter, Depends
from app.schemas.stats import StatsResponse, TermFrequency
from app.services.stats_service import StatsService
from app.core.dependencies import get_stats_service, require_admin_role


router = APIRouter()


@router.get("/admin/stats", response_model=StatsResponse)
async def get_statistics(
    stats_service: StatsService = Depends(get_stats_service),
    admin_user: dict = Depends(require_admin_role)
):
    """
    Get search engine statistics.
    
    Requires admin role.
    
    Returns:
    - Total number of documents
    - Total unique terms
    - Most common terms with frequencies
    """
    stats = await stats_service.get_statistics()
    
    return StatsResponse(
        total_documents=stats["total_documents"],
        total_unique_terms=stats["total_unique_terms"],
        most_common_terms=[
            TermFrequency(term=item["term"], frequency=item["frequency"])
            for item in stats["most_common_terms"]
        ]
    )

