import pytest
from app.infrastructure.search_engine import BooleanSearchEngine
from app.domain.entities.document import Document
from app.domain.value_objects.boolean_query import BooleanQuery


def test_search_single_term():
    """Test search with single term."""
    # Arrange
    engine = BooleanSearchEngine()
    doc1 = Document(id="1", content="Este é um contrato de prestação de serviços")
    doc2 = Document(id="2", content="Responsabilidade civil e dano moral")
    engine.index_documents([doc1, doc2])
    
    # Act
    query = BooleanQuery("contrato")
    results = engine.search(query)
    
    # Assert
    assert len(results) == 1
    assert results[0].id == "1"


def test_search_and_operator():
    """Test search with AND operator."""
    # Arrange
    engine = BooleanSearchEngine()
    doc1 = Document(id="1", content="contrato de responsabilidade")
    doc2 = Document(id="2", content="contrato apenas")
    doc3 = Document(id="3", content="responsabilidade apenas")
    engine.index_documents([doc1, doc2, doc3])
    
    # Act
    query = BooleanQuery("contrato AND responsabilidade")
    results = engine.search(query)
    
    # Assert
    assert len(results) == 1
    assert results[0].id == "1"


def test_search_or_operator():
    """Test search with OR operator."""
    # Arrange
    engine = BooleanSearchEngine()
    doc1 = Document(id="1", content="trabalho em empresa")
    doc2 = Document(id="2", content="emprego formal")
    doc3 = Document(id="3", content="outro assunto")
    engine.index_documents([doc1, doc2, doc3])
    
    # Act
    query = BooleanQuery("trabalho OR emprego")
    results = engine.search(query)
    
    # Assert
    assert len(results) == 2
    assert any(doc.id == "1" for doc in results)
    assert any(doc.id == "2" for doc in results)


def test_search_not_operator():
    """Test search with NOT operator."""
    # Arrange
    engine = BooleanSearchEngine()
    doc1 = Document(id="1", content="trabalho")
    doc2 = Document(id="2", content="trabalho recurso")
    doc3 = Document(id="3", content="recurso")
    engine.index_documents([doc1, doc2, doc3])
    
    # Act
    query = BooleanQuery("trabalho NOT recurso")
    results = engine.search(query)
    
    # Assert
    # Should return docs with "trabalho" but not "recurso"
    assert len(results) == 1
    assert results[0].id == "1"


def test_get_statistics():
    """Test getting search engine statistics."""
    # Arrange
    engine = BooleanSearchEngine()
    doc1 = Document(id="1", content="contrato responsabilidade")
    doc2 = Document(id="2", content="contrato dano")
    engine.index_documents([doc1, doc2])
    
    # Act
    total_docs = engine.get_total_documents()
    term_freq = engine.get_term_frequencies()
    
    # Assert
    assert total_docs == 2
    assert "contrato" in term_freq
    assert term_freq["contrato"] == 2

