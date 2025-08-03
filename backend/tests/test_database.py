import pytest
from unittest.mock import Mock, patch
from database import DatabaseManager

class TestDatabaseManager:
    
    @patch('database.elasticsearch.Elasticsearch')
    def test_init(self, mock_es):
        """Test DatabaseManager initialization."""
        db = DatabaseManager()
        assert db.current_kb_id is None
        mock_es.assert_called_once()
    
    @patch('database.elasticsearch.Elasticsearch')
    def test_create_knowledge_base(self, mock_es):
        """Test creating a knowledge base."""
        mock_client = Mock()
        mock_es.return_value = mock_client
        
        db = DatabaseManager()
        db.create_knowledge_base("kb1", "Test KB", "Description")
        
        mock_client.index.assert_called_once()
        call_args = mock_client.index.call_args
        assert call_args[1]["index"] == "knowledge_bases"
        assert call_args[1]["id"] == "kb1"
        assert call_args[1]["body"]["name"] == "Test KB"
    
    @patch('database.elasticsearch.Elasticsearch')
    def test_list_knowledge_bases(self, mock_es):
        """Test listing knowledge bases."""
        mock_client = Mock()
        mock_client.search.return_value = {
            "hits": {
                "hits": [
                    {"_source": {"id": "kb1", "name": "KB 1"}},
                    {"_source": {"id": "kb2", "name": "KB 2"}}
                ]
            }
        }
        mock_es.return_value = mock_client
        
        db = DatabaseManager()
        result = db.list_knowledge_bases()
        
        assert len(result) == 2
        assert result[0]["name"] == "KB 1"
    
    @patch('database.elasticsearch.Elasticsearch')
    def test_switch_knowledge_base(self, mock_es):
        """Test switching knowledge base."""
        db = DatabaseManager()
        db.switch_knowledge_base("kb1")
        
        assert db.current_kb_id == "kb1"
    
    @patch('database.elasticsearch.Elasticsearch')
    def test_add_knowledge_entry(self, mock_es):
        """Test adding a knowledge entry."""
        mock_client = Mock()
        mock_es.return_value = mock_client
        
        db = DatabaseManager()
        db.current_kb_id = "kb1"
        
        db.add_knowledge_entry(
            "entry1", 
            "Test content", 
            "Test location", 
            "40.7,-74.0",
            ["image1.jpg"],
            ["video1.mp4"]
        )
        
        mock_client.index.assert_called()
        call_args = mock_client.index.call_args
        assert call_args[1]["index"] == "knowledge_entries"
        assert call_args[1]["body"]["content"] == "Test content"
    
    @patch('database.elasticsearch.Elasticsearch')
    def test_add_knowledge_entry_no_kb(self, mock_es):
        """Test adding entry without selecting knowledge base."""
        db = DatabaseManager()
        # current_kb_id is None
        
        with pytest.raises(Exception, match="No knowledge base selected"):
            db.add_knowledge_entry("entry1", "content")
    
    @patch('database.elasticsearch.Elasticsearch')
    def test_get_entry_by_id(self, mock_es):
        """Test getting entry by ID."""
        mock_client = Mock()
        mock_client.get.return_value = {
            "_source": {"id": "entry1", "content": "Test content"}
        }
        mock_es.return_value = mock_client
        
        db = DatabaseManager()
        result = db.get_entry_by_id("entry1")
        
        assert result["content"] == "Test content"
    
    @patch('database.elasticsearch.Elasticsearch')
    def test_get_entry_by_id_not_found(self, mock_es):
        """Test getting non-existent entry."""
        mock_client = Mock()
        mock_client.get.side_effect = Exception("Not found")
        mock_es.return_value = mock_client
        
        db = DatabaseManager()
        result = db.get_entry_by_id("nonexistent")
        
        assert result is None
    
    @patch('database.elasticsearch.Elasticsearch')
    def test_update_knowledge_entry(self, mock_es):
        """Test updating a knowledge entry."""
        mock_client = Mock()
        mock_es.return_value = mock_client
        
        db = DatabaseManager()
        db.update_knowledge_entry("entry1", "Updated content", "New location")
        
        mock_client.update.assert_called_once()
        call_args = mock_client.update.call_args
        assert call_args[1]["id"] == "entry1"
        assert call_args[1]["body"]["doc"]["content"] == "Updated content"
    
    @patch('database.elasticsearch.Elasticsearch')
    def test_delete_knowledge_entry(self, mock_es):
        """Test deleting a knowledge entry."""
        mock_client = Mock()
        mock_es.return_value = mock_client
        
        db = DatabaseManager()
        db.delete_knowledge_entry("entry1")
        
        mock_client.delete.assert_called_once_with(
            index="knowledge_entries", 
            id="entry1"
        )
    
    @patch('database.elasticsearch.Elasticsearch')
    def test_list_knowledge_entries(self, mock_es):
        """Test listing knowledge entries."""
        mock_client = Mock()
        mock_client.search.return_value = {
            "hits": {
                "hits": [
                    {
                        "_id": "entry1",
                        "_source": {"content": "Content 1"}
                    },
                    {
                        "_id": "entry2", 
                        "_source": {"content": "Content 2"}
                    }
                ]
            }
        }
        mock_es.return_value = mock_client
        
        db = DatabaseManager()
        db.current_kb_id = "kb1"
        
        result = db.list_knowledge_entries()
        
        assert len(result) == 2
        assert result[0]["id"] == "entry1"
        assert result[0]["content"] == "Content 1"
    
    @patch('database.elasticsearch.Elasticsearch')
    def test_list_entries_no_kb(self, mock_es):
        """Test listing entries without selecting knowledge base."""
        db = DatabaseManager()
        # current_kb_id is None
        
        result = db.list_knowledge_entries()
        assert result == []
    
    @patch('database.elasticsearch.Elasticsearch')
    def test_get_references(self, mock_es):
        """Test getting references by entry IDs."""
        mock_client = Mock()
        mock_client.mget.return_value = {
            "docs": [
                {"found": True, "_source": {"content": "Content 1"}},
                {"found": True, "_source": {"content": "Content 2"}},
                {"found": False}  # This should be filtered out
            ]
        }
        mock_es.return_value = mock_client
        
        db = DatabaseManager()
        result = db.get_references(["entry1", "entry2", "entry3"])
        
        assert len(result) == 2
        assert result[0]["content"] == "Content 1"
    
    @patch('database.elasticsearch.Elasticsearch')
    def test_get_references_empty_list(self, mock_es):
        """Test getting references with empty entry list."""
        db = DatabaseManager()
        result = db.get_references([])
        
        assert result == []