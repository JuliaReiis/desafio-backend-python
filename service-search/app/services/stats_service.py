from typing import List, Tuple
from app.infrastructure.search_engine import BooleanSearchEngine


class StatsService:
    """Service for statistics operations."""
    
    def __init__(self, search_engine: BooleanSearchEngine):
        self.search_engine = search_engine
    
    async def get_statistics(self) -> dict:
        """Get search engine statistics."""
        total_docs = self.search_engine.get_total_documents()
        term_frequencies = self.search_engine.get_term_frequencies()
        
        # Get top 10 most common terms
        sorted_terms = sorted(
            term_frequencies.items(),
            key=lambda x: x[1],
            reverse=True
        )[:10]
        
        most_common_terms = [
            {"term": term, "frequency": freq}
            for term, freq in sorted_terms
        ]
        
        return {
            "total_documents": total_docs,
            "total_unique_terms": len(term_frequencies),
            "most_common_terms": most_common_terms
        }

