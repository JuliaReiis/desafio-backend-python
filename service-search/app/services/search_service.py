from typing import List
from app.domain.value_objects.boolean_query import BooleanQuery
from app.domain.entities.document import Document
from app.infrastructure.search_engine import BooleanSearchEngine


class SearchService:
    """Service for search operations."""
    
    def __init__(self, search_engine: BooleanSearchEngine):
        self.search_engine = search_engine
    
    async def search(self, query_string: str) -> List[Document]:
        """Execute search query."""
        query = BooleanQuery(query_string)
        results = self.search_engine.search(query)
        return results

