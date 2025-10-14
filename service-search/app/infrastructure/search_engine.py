from typing import List, Dict, Set
from collections import defaultdict
import re
from app.domain.entities.document import Document
from app.domain.value_objects.boolean_query import BooleanQuery, BooleanOperator


class InvertedIndex:
    """Inverted index for efficient text search."""
    
    def __init__(self):
        self._index: Dict[str, Set[str]] = defaultdict(set)
    
    def index_document(self, document: Document) -> None:
        """Add document to the inverted index."""
        terms = self._tokenize(document.content)
        for term in terms:
            self._index[term].add(document.id)
    
    def search_term(self, term: str) -> Set[str]:
        """Search for documents containing a term."""
        term = term.lower()
        return self._index.get(term, set())
    
    @staticmethod
    def _tokenize(text: str) -> List[str]:
        """Tokenize text into terms."""
        text = re.sub(r'[^\w\s]', ' ', text.lower())
        return [word for word in text.split() if word]


class BooleanSearchEngine:
    """Search engine with boolean query support."""
    
    def __init__(self):
        self._index = InvertedIndex()
        self._documents: Dict[str, Document] = {}
    
    def index_documents(self, documents: List[Document]) -> None:
        """Index multiple documents."""
        for document in documents:
            self._documents[document.id] = document
            self._index.index_document(document)
    
    def search(self, query: BooleanQuery) -> List[Document]:
        """Execute boolean search query."""
        result_ids = self._execute_query(query)
        return [self._documents[doc_id] for doc_id in result_ids if doc_id in self._documents]
    
    def _execute_query(self, query: BooleanQuery) -> Set[str]:
        """Execute boolean query and return matching document IDs."""
        tokens = query.tokens
        
        if not tokens:
            return set()
        
        result_set: Set[str] = None
        current_operator = BooleanOperator.OR
        not_next = False
        
        for token in tokens:
            if token.is_operator:
                if token.value == BooleanOperator.NOT.value:
                    not_next = True
                    current_operator = BooleanOperator.AND
                else:
                    current_operator = BooleanOperator(token.value)
            else:
                term_docs = self._index.search_term(token.value)
                
                if result_set is None:
                    result_set = term_docs
                elif current_operator == BooleanOperator.AND:
                    if not_next:
                        result_set = result_set - term_docs
                        not_next = False
                    else:
                        result_set = result_set.intersection(term_docs)
                elif current_operator == BooleanOperator.OR:
                    result_set = result_set.union(term_docs)
        
        return result_set if result_set is not None else set()
    
    def get_term_frequencies(self) -> Dict[str, int]:
        """Get term frequencies across all documents."""
        return {term: len(doc_ids) for term, doc_ids in self._index._index.items()}
    
    def get_total_documents(self) -> int:
        """Get total number of indexed documents."""
        return len(self._documents)

