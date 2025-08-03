import pytest
from unittest.mock import Mock, patch
from rag import RAGManager

class TestRAGManager:
    
    @patch('rag.chromadb.Client')
    def test_init(self, mock_chroma_client):
        """Test RAGManager initialization."""
        rag = RAGManager()
        assert rag.current_kb_collection is None
        assert rag.current_kb_id is None
        mock_chroma_client.assert_called_once()
    
    @patch('rag.chromadb.Client')
    def test_switch_knowledge_base_existing(self, mock_chroma_client):
        """Test switching to existing knowledge base."""
        mock_client = Mock()
        mock_collection = Mock()
        mock_client.get_collection.return_value = mock_collection
        mock_chroma_client.return_value = mock_client
        
        rag = RAGManager()
        rag.switch_knowledge_base("kb1")
        
        assert rag.current_kb_id == "kb1"
        assert rag.current_kb_collection == mock_collection
        mock_client.get_collection.assert_called_once_with(name="kb1")
    
    @patch('rag.chromadb.Client')
    def test_switch_knowledge_base_new(self, mock_chroma_client):
        """Test switching to new knowledge base."""
        mock_client = Mock()
        mock_collection = Mock()
        mock_client.get_collection.side_effect = Exception("Collection not found")
        mock_client.create_collection.return_value = mock_collection
        mock_chroma_client.return_value = mock_client
        
        rag = RAGManager()
        rag.switch_knowledge_base("kb1")
        
        assert rag.current_kb_id == "kb1"
        assert rag.current_kb_collection == mock_collection
        mock_client.create_collection.assert_called_once_with(name="kb1")
    
    @patch('rag.chromadb.Client')
    def test_delete_knowledge_base(self, mock_chroma_client):
        """Test deleting knowledge base."""
        mock_client = Mock()
        mock_chroma_client.return_value = mock_client
        
        rag = RAGManager()
        rag.delete_knowledge_base("kb1")
        
        mock_client.delete_collection.assert_called_once_with(name="kb1")
    
    @patch('rag.chromadb.Client')
    def test_delete_knowledge_base_not_found(self, mock_chroma_client):
        """Test deleting non-existent knowledge base."""
        mock_client = Mock()
        mock_client.delete_collection.side_effect = Exception("Collection not found")
        mock_chroma_client.return_value = mock_client
        
        rag = RAGManager()
        # Should not raise exception
        rag.delete_knowledge_base("nonexistent")
    
    @patch('rag.chromadb.Client')
    def test_add_knowledge_entry(self, mock_chroma_client):
        """Test adding knowledge entry."""
        mock_client = Mock()
        mock_collection = Mock()
        mock_chroma_client.return_value = mock_client
        
        rag = RAGManager()
        rag.current_kb_collection = mock_collection
        
        rag.add_knowledge_entry("entry1", "This is test content")
        
        mock_collection.add.assert_called_once_with(
            documents=["This is test content"],
            ids=["entry1"]
        )
    
    @patch('rag.chromadb.Client')
    def test_add_knowledge_entry_no_collection(self, mock_chroma_client):
        """Test adding entry without selecting collection."""
        rag = RAGManager()
        # current_kb_collection is None
        
        with pytest.raises(Exception, match="No knowledge base collection selected"):
            rag.add_knowledge_entry("entry1", "content")
    
    @patch('rag.chromadb.Client')
    def test_retrieve_relevant_entries(self, mock_chroma_client):
        """Test retrieving relevant entries."""
        mock_client = Mock()
        mock_collection = Mock()
        mock_collection.query.return_value = {
            "ids": [["entry1", "entry2", "entry3"]],
            "distances": [[0.1, 0.2, 0.3]]
        }
        mock_chroma_client.return_value = mock_client
        
        rag = RAGManager()
        rag.current_kb_collection = mock_collection
        
        result = rag.retrieve_relevant_entries("test query", n_results=3)
        
        assert result == ["entry1", "entry2", "entry3"]
        mock_collection.query.assert_called_once_with(
            query_texts=["test query"],
            n_results=3
        )
    
    @patch('rag.chromadb.Client')
    def test_retrieve_relevant_entries_no_results(self, mock_chroma_client):
        """Test retrieving entries with no results."""
        mock_client = Mock()
        mock_collection = Mock()
        mock_collection.query.return_value = {"ids": []}
        mock_chroma_client.return_value = mock_client
        
        rag = RAGManager()
        rag.current_kb_collection = mock_collection
        
        result = rag.retrieve_relevant_entries("test query")
        
        assert result == []
    
    @patch('rag.chromadb.Client')
    def test_retrieve_relevant_entries_no_collection(self, mock_chroma_client):
        """Test retrieving entries without selecting collection."""
        rag = RAGManager()
        # current_kb_collection is None
        
        with pytest.raises(Exception, match="No knowledge base collection selected"):
            rag.retrieve_relevant_entries("query")
    
    @patch('rag.chromadb.Client')
    def test_update_knowledge_entry(self, mock_chroma_client):
        """Test updating knowledge entry."""
        mock_client = Mock()
        mock_collection = Mock()
        mock_chroma_client.return_value = mock_client
        
        rag = RAGManager()
        rag.current_kb_collection = mock_collection
        
        rag.update_knowledge_entry("entry1", "Updated content")
        
        # Should delete then add
        mock_collection.delete.assert_called_once_with(ids=["entry1"])
        mock_collection.add.assert_called_once_with(
            documents=["Updated content"],
            ids=["entry1"]
        )
    
    @patch('rag.chromadb.Client')
    def test_update_knowledge_entry_no_collection(self, mock_chroma_client):
        """Test updating entry without selecting collection."""
        rag = RAGManager()
        # current_kb_collection is None
        
        with pytest.raises(Exception, match="No knowledge base collection selected"):
            rag.update_knowledge_entry("entry1", "content")
    
    @patch('rag.chromadb.Client')
    def test_delete_knowledge_entry(self, mock_chroma_client):
        """Test deleting knowledge entry."""
        mock_client = Mock()
        mock_collection = Mock()
        mock_chroma_client.return_value = mock_client
        
        rag = RAGManager()
        rag.current_kb_collection = mock_collection
        
        rag.delete_knowledge_entry("entry1")
        
        mock_collection.delete.assert_called_once_with(ids=["entry1"])
    
    @patch('rag.chromadb.Client')
    def test_delete_knowledge_entry_not_found(self, mock_chroma_client):
        """Test deleting non-existent entry."""
        mock_client = Mock()
        mock_collection = Mock()
        mock_collection.delete.side_effect = Exception("Entry not found")
        mock_chroma_client.return_value = mock_client
        
        rag = RAGManager()
        rag.current_kb_collection = mock_collection
        
        # Should not raise exception
        rag.delete_knowledge_entry("nonexistent")
    
    @patch('rag.chromadb.Client')
    def test_delete_knowledge_entry_no_collection(self, mock_chroma_client):
        """Test deleting entry without selecting collection."""
        rag = RAGManager()
        # current_kb_collection is None
        
        with pytest.raises(Exception, match="No knowledge base collection selected"):
            rag.delete_knowledge_entry("entry1")