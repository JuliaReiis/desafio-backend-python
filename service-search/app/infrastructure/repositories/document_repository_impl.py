import json
from typing import List, Dict
from app.domain.entities.document import Document
from app.domain.repositories.document_repository import DocumentRepository


class InMemoryDocumentRepository(DocumentRepository):
    """In-memory implementation of DocumentRepository."""
    
    def __init__(self):
        self._documents: Dict[str, Document] = {}
    
    async def get_all(self) -> List[Document]:
        """Get all documents."""
        return list(self._documents.values())
    
    async def count(self) -> int:
        """Count total documents."""
        return len(self._documents)
    
    async def load_from_file(self, file_path: str) -> None:
        """Load documents from JSON file."""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            if isinstance(data, list):
                documents_data = data
            elif isinstance(data, dict) and 'documents' in data:
                documents_data = data['documents']
            else:
                documents_data = []
            
            for idx, item in enumerate(documents_data):
                if isinstance(item, dict):
                    doc_id = str(item.get('id', str(idx)))
                    
                    content_parts = []
                    
                    if item.get('content'):
                        content_parts.append(item['content'])
                    if item.get('text'):
                        content_parts.append(item['text'])
                    if item.get('ementa'):
                        content_parts.append(item['ementa'])
                    
                    if item.get('assunto'):
                        content_parts.append(item['assunto'])
                    if item.get('classe'):
                        content_parts.append(item['classe'])
                    
                    content = ' '.join(content_parts) if content_parts else str(item)
                    
                    metadata = {k: v for k, v in item.items() if k not in ['id', 'content', 'text', 'ementa', 'assunto', 'classe']}
                    
                    if item.get('tribunal'):
                        metadata['tribunal'] = item['tribunal']
                    if item.get('relator'):
                        metadata['relator'] = item['relator']
                    if item.get('data_julgamento'):
                        metadata['data_julgamento'] = item['data_julgamento']
                    if item.get('assunto'):
                        metadata['assunto'] = item['assunto']
                    if item.get('classe'):
                        metadata['classe'] = item['classe']
                else:
                    doc_id = str(idx)
                    content = str(item)
                    metadata = {}
                
                document = Document(id=doc_id, content=content, metadata=metadata)
                self._documents[doc_id] = document
                
        except FileNotFoundError:
            pass
        except json.JSONDecodeError:
            pass

