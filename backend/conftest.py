import pytest
import asyncio
import os
import tempfile
import shutil
from fastapi.testclient import TestClient
from unittest.mock import Mock, patch

# Set test environment variables before importing
os.environ["LLM_BASE_URL"] = "http://mock-llm-api.com/v1"
os.environ["LLM_MODEL_NAME"] = "mock-model"
os.environ["LLM_API_KEY"] = "mock-api-key"
os.environ["VISION_MODEL_NAME"] = "mock-vision-model"
os.environ["ELASTICSEARCH_URL"] = "http://localhost:9200"

# Mock external connections before importing main
with patch('elasticsearch.Elasticsearch'), \
     patch('chromadb.Client'), \
     patch('openai.OpenAI'):
    # Import app with mocked external connections
    from main import app

@pytest.fixture(scope="session")
def event_loop():
    """Create an instance of the default event loop for the test session."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()

@pytest.fixture
def client():
    """Create a test client for the FastAPI app."""
    return TestClient(app)

@pytest.fixture
def temp_dir():
    """Create a temporary directory for testing."""
    temp_path = tempfile.mkdtemp()
    yield temp_path
    shutil.rmtree(temp_path)

@pytest.fixture
def mock_es_client():
    """Mock Elasticsearch client."""
    mock_client = Mock()
    mock_client.indices.exists.return_value = True
    mock_client.index.return_value = {"_id": "test-id"}
    mock_client.search.return_value = {
        "hits": {
            "hits": [
                {
                    "_id": "test-entry-1",
                    "_source": {
                        "id": "test-entry-1",
                        "content": "Test content",
                        "location": "Test location",
                        "coordinates": "40.7128,-74.0060",
                        "image_paths": [],
                        "video_paths": [],
                        "created_at": "2024-01-01T00:00:00Z"
                    }
                }
            ]
        }
    }
    mock_client.get.return_value = {
        "_source": {
            "id": "test-entry-1",
            "content": "Test content",
            "location": "Test location"
        }
    }
    mock_client.mget.return_value = {
        "docs": [
            {
                "found": True,
                "_source": {
                    "id": "test-entry-1",
                    "content": "Test content"
                }
            }
        ]
    }
    return mock_client

@pytest.fixture
def mock_chroma_client():
    """Mock Chroma client."""
    mock_client = Mock()
    mock_collection = Mock()
    mock_collection.query.return_value = {
        "ids": [["test-entry-1", "test-entry-2"]],
        "distances": [[0.1, 0.2]]
    }
    mock_client.get_collection.return_value = mock_collection
    mock_client.create_collection.return_value = mock_collection
    return mock_client

@pytest.fixture
def mock_openai_client():
    """Mock OpenAI client."""
    mock_client = Mock()
    mock_response = Mock()
    mock_response.choices[0].message.content = "Mocked AI response"
    mock_client.chat.completions.create.return_value = mock_response
    return mock_client

@pytest.fixture
def sample_knowledge_base():
    """Sample knowledge base data."""
    return {
        "id": "test-kb-1",
        "name": "Test Knowledge Base",
        "description": "A test knowledge base",
        "created_at": "2024-01-01T00:00:00Z"
    }

@pytest.fixture
def sample_knowledge_entry():
    """Sample knowledge entry data."""
    return {
        "id": "test-entry-1",
        "kb_id": "test-kb-1",
        "content": "This is a test knowledge entry about machine learning.",
        "location": "San Francisco, CA",
        "coordinates": "37.7749,-122.4194",
        "image_paths": ["test_image.jpg"],
        "video_paths": ["test_video.mp4"],
        "created_at": "2024-01-01T00:00:00Z"
    }