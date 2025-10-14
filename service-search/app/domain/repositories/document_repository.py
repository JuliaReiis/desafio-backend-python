from abc import ABC, abstractmethod
from typing import List
from app.domain.entities.document import Document


class DocumentRepository(ABC):
    """Abstract repository for Document entity."""
    
    @abstractmethod
    async def get_all(self) -> List[Document]:
        """Get all documents."""
        pass
    
    @abstractmethod
    async def count(self) -> int:
        """Count total documents."""
        pass
    
    @abstractmethod
    async def load_from_file(self, file_path: str) -> None:
        """Load documents from file."""
        pass

