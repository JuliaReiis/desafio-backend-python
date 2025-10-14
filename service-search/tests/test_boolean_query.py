import pytest
from app.domain.value_objects.boolean_query import BooleanQuery, BooleanOperator


def test_parse_simple_query():
    """Test parsing a simple query without operators."""
    query = BooleanQuery("contrato responsabilidade")
    
    assert len(query.tokens) == 2
    assert not query.tokens[0].is_operator
    assert query.tokens[0].value == "contrato"
    assert query.tokens[1].value == "responsabilidade"


def test_parse_and_query():
    """Test parsing query with AND operator."""
    query = BooleanQuery("contrato AND responsabilidade")
    
    assert len(query.tokens) == 3
    assert query.tokens[0].value == "contrato"
    assert query.tokens[1].is_operator
    assert query.tokens[1].value == "AND"
    assert query.tokens[2].value == "responsabilidade"


def test_parse_or_query():
    """Test parsing query with OR operator."""
    query = BooleanQuery("trabalho OR emprego")
    
    assert len(query.tokens) == 3
    assert query.has_operator(BooleanOperator.OR)


def test_parse_not_query():
    """Test parsing query with NOT operator."""
    query = BooleanQuery("trabalho NOT recurso")
    
    assert len(query.tokens) == 3
    assert query.has_operator(BooleanOperator.NOT)


def test_parse_complex_query():
    """Test parsing complex query with multiple operators."""
    query = BooleanQuery("contrato AND responsabilidade OR dano NOT recurso")
    
    assert len(query.tokens) == 7
    assert query.has_operator(BooleanOperator.AND)
    assert query.has_operator(BooleanOperator.OR)
    assert query.has_operator(BooleanOperator.NOT)


def test_get_terms():
    """Test extracting search terms."""
    query = BooleanQuery("contrato AND responsabilidade")
    terms = query.get_terms()
    
    assert len(terms) == 2
    assert "contrato" in terms
    assert "responsabilidade" in terms
    assert "AND" not in terms

