import pytest
import httpx
import asyncio
import time
from datetime import datetime

# Integration tests that require actual services running
class TestIntegration:
    
    @pytest.fixture(scope="class")
    def base_url(self):
        return "http://localhost:8000"
    
    @pytest.fixture(scope="class")
    async def client(self, base_url):
        async with httpx.AsyncClient(base_url=base_url, timeout=30.0) as client:
            # Wait for service to be ready
            for _ in range(30):  # Wait up to 30 seconds
                try:
                    response = await client.get("/api/knowledge-bases")
                    if response.status_code == 200:
                        break
                except:
                    pass
                await asyncio.sleep(1)
            yield client
    
    @pytest.mark.integration
    async def test_api_health(self, client):
        """Test basic API health."""
        response = await client.get("/api/knowledge-bases")
        assert response.status_code == 200
    
    @pytest.mark.integration
    async def test_knowledge_base_workflow(self, client):
        """Test complete knowledge base workflow."""
        # Create knowledge base
        kb_data = {
            "name": f"Integration Test KB {datetime.now().isoformat()}",
            "description": "Test knowledge base for integration testing"
        }
        
        response = await client.post("/api/knowledge-bases", json=kb_data)
        assert response.status_code == 200
        
        kb_result = response.json()
        kb_id = kb_result["id"]
        assert kb_result["name"] == kb_data["name"]
        
        # Switch to the knowledge base
        response = await client.post("/api/knowledge-bases/switch", json={
            "kb_id": kb_id
        })
        assert response.status_code == 200
        
        # Add knowledge entry
        entry_data = {
            "content": "This is an integration test entry about artificial intelligence.",
            "location": "Test Lab",
            "coordinates": "37.7749,-122.4194"
        }
        
        response = await client.post("/api/knowledge", data=entry_data)
        assert response.status_code == 200
        
        entry_result = response.json()
        entry_id = entry_result["id"]
        assert "enhanced_content" in entry_result
        
        # Query the knowledge base
        query_data = {"query": "What is artificial intelligence?"}
        response = await client.post("/api/query", json=query_data)
        assert response.status_code == 200
        
        query_result = response.json()
        assert query_result["query"] == query_data["query"]
        assert "response" in query_result
        assert "references" in query_result
        assert len(query_result["references"]) > 0
        
        # Update the knowledge entry
        update_data = {
            "entry_id": entry_id,
            "content": "Updated content about AI and machine learning.",
            "location": "Updated Test Lab"
        }
        
        response = await client.put(f"/api/knowledge/{entry_id}", json=update_data)
        assert response.status_code == 200
        
        # Get the updated entry
        response = await client.get(f"/api/knowledge/{entry_id}")
        assert response.status_code == 200
        
        updated_entry = response.json()
        assert "Updated content" in updated_entry["content"]
        
        # List entries
        response = await client.get("/api/knowledge")
        assert response.status_code == 200
        
        entries = response.json()
        assert len(entries) >= 1
        
        # Delete the entry
        response = await client.delete(f"/api/knowledge/{entry_id}")
        assert response.status_code == 200
        
        # Verify entry is deleted
        response = await client.get(f"/api/knowledge/{entry_id}")
        assert response.status_code == 404
    
    @pytest.mark.integration
    async def test_llm_config_workflow(self, client):
        """Test LLM configuration workflow."""
        # Get current config
        response = await client.get("/api/llm-config")
        assert response.status_code == 200
        
        original_config = response.json()
        
        # Update config
        new_config = {
            "base_url": "https://api.example.com/v1",
            "model_name": "test-model",
            "api_key": "test-api-key"
        }
        
        response = await client.post("/api/llm-config", json=new_config)
        assert response.status_code == 200
        
        # Verify config was updated
        response = await client.get("/api/llm-config")
        assert response.status_code == 200
        
        updated_config = response.json()
        assert updated_config["base_url"] == new_config["base_url"]
        assert updated_config["model_name"] == new_config["model_name"]
        
        # Restore original config
        response = await client.post("/api/llm-config", json=original_config)
        assert response.status_code == 200
    
    @pytest.mark.integration
    async def test_file_upload_workflow(self, client):
        """Test file upload workflow."""
        # Create a test knowledge base first
        kb_data = {
            "name": f"File Test KB {datetime.now().isoformat()}",
            "description": "Knowledge base for file upload testing"
        }
        
        response = await client.post("/api/knowledge-bases", json=kb_data)
        assert response.status_code == 200
        kb_id = response.json()["id"]
        
        # Switch to it
        response = await client.post("/api/knowledge-bases/switch", json={
            "kb_id": kb_id
        })
        assert response.status_code == 200
        
        # Create test file content
        test_image_content = b"fake image data for testing"
        test_video_content = b"fake video data for testing"
        
        # Upload files with knowledge entry
        files = {
            "images": ("test.jpg", test_image_content, "image/jpeg"),
            "videos": ("test.mp4", test_video_content, "video/mp4")
        }
        
        data = {
            "content": "This entry contains test media files.",
            "location": "Test Location"
        }
        
        response = await client.post("/api/knowledge", data=data, files=files)
        assert response.status_code == 200
        
        result = response.json()
        assert "enhanced_content" in result
        assert "id" in result
    
    @pytest.mark.integration
    async def test_error_handling(self, client):
        """Test API error handling."""
        # Test non-existent entry
        response = await client.get("/api/knowledge/nonexistent-id")
        assert response.status_code == 404
        
        # Test invalid knowledge base switch
        response = await client.post("/api/knowledge-bases/switch", json={
            "kb_id": "nonexistent-kb"
        })
        # Should handle gracefully, may return 500 or other error
        assert response.status_code >= 400
        
        # Test invalid query
        response = await client.post("/api/query", json={})
        assert response.status_code >= 400
    
    @pytest.mark.integration
    async def test_concurrent_requests(self, client):
        """Test handling concurrent requests."""
        # Create multiple knowledge bases concurrently
        tasks = []
        for i in range(5):
            kb_data = {
                "name": f"Concurrent Test KB {i} {datetime.now().isoformat()}",
                "description": f"Concurrent test {i}"
            }
            task = client.post("/api/knowledge-bases", json=kb_data)
            tasks.append(task)
        
        responses = await asyncio.gather(*tasks)
        
        # All should succeed
        for response in responses:
            assert response.status_code == 200
            result = response.json()
            assert "id" in result
            assert "name" in result
    
    @pytest.mark.integration
    @pytest.mark.slow
    async def test_large_content_handling(self, client):
        """Test handling large content."""
        # Create knowledge base
        kb_data = {
            "name": f"Large Content Test {datetime.now().isoformat()}",
            "description": "Test for large content handling"
        }
        
        response = await client.post("/api/knowledge-bases", json=kb_data)
        assert response.status_code == 200
        kb_id = response.json()["id"]
        
        # Switch to it
        response = await client.post("/api/knowledge-bases/switch", json={
            "kb_id": kb_id
        })
        assert response.status_code == 200
        
        # Create large content
        large_content = "This is a test entry. " * 1000  # ~20KB content
        
        entry_data = {
            "content": large_content,
            "location": "Large Content Test Lab"
        }
        
        response = await client.post("/api/knowledge", data=entry_data)
        assert response.status_code == 200
        
        result = response.json()
        assert "id" in result