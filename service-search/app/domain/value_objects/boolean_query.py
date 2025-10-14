from enum import Enum
from typing import List, Set
import re


class BooleanOperator(str, Enum):
    """Boolean operators for search queries."""
    AND = "AND"
    OR = "OR"
    NOT = "NOT"


class QueryToken:
    """Represents a token in a boolean query."""
    
    def __init__(self, value: str, is_operator: bool = False):
        self.value = value
        self.is_operator = is_operator


class BooleanQuery:
    """Represents a parsed boolean search query."""
    
    def __init__(self, query_string: str):
        self.original_query = query_string
        self.tokens = self._parse(query_string)
    
    def _parse(self, query_string: str) -> List[QueryToken]:
        """Parse query string into tokens."""
        tokens = []
        
        pattern = r'\b(AND|OR|NOT)\b'
        parts = re.split(pattern, query_string, flags=re.IGNORECASE)
        
        for part in parts:
            part = part.strip()
            if not part:
                continue
            
            upper_part = part.upper()
            if upper_part in ["AND", "OR", "NOT"]:
                tokens.append(QueryToken(upper_part, is_operator=True))
            else:
                terms = part.split()
                for term in terms:
                    if term:
                        tokens.append(QueryToken(term.lower(), is_operator=False))
        
        return tokens
    
    def get_terms(self) -> Set[str]:
        """Get all search terms (non-operators)."""
        return {token.value for token in self.tokens if not token.is_operator}
    
    def has_operator(self, operator: BooleanOperator) -> bool:
        """Check if query contains specific operator."""
        return any(
            token.is_operator and token.value == operator.value
            for token in self.tokens
        )

