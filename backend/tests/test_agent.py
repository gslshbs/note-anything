import pytest
from unittest.mock import Mock, patch, mock_open
from agent import AgentManager

class TestAgentManager:
    
    @patch('agent.OpenAI')
    def test_init(self, mock_openai):
        """Test AgentManager initialization."""
        agent = AgentManager()
        # Model name could be either mock-model or test-model depending on test order
        assert agent.model_name in ["mock-model", "test-model"] 
        assert agent.vision_model == "mock-vision-model"
        mock_openai.assert_called_once()
    
    @patch('agent.OpenAI')
    def test_generate_concise_response(self, mock_openai):
        """Test generating concise response."""
        mock_client = Mock()
        mock_response = Mock()
        mock_choice = Mock()
        mock_message = Mock()
        mock_message.content = "This is a concise response."
        mock_choice.message = mock_message
        mock_response.choices = [mock_choice]
        mock_client.chat.completions.create.return_value = mock_response
        mock_openai.return_value = mock_client
        
        agent = AgentManager()
        
        relevant_entries = [
            {"content": "Entry 1 content"},
            {"content": "Entry 2 content"}
        ]
        
        result = agent.generate_concise_response("What did I learn?", relevant_entries)
        
        assert result == "This is a concise response."
        mock_client.chat.completions.create.assert_called_once()
    
    @patch('agent.OpenAI')
    def test_generate_concise_response_with_strings(self, mock_openai):
        """Test generating response with string entries."""
        mock_client = Mock()
        mock_response = Mock()
        mock_choice = Mock()
        mock_message = Mock()
        mock_message.content = "Response from strings."
        mock_choice.message = mock_message
        mock_response.choices = [mock_choice]
        mock_client.chat.completions.create.return_value = mock_response
        mock_openai.return_value = mock_client
        
        agent = AgentManager()
        
        relevant_entries = ["String entry 1", "String entry 2"]
        
        result = agent.generate_concise_response("Query", relevant_entries)
        
        assert result == "Response from strings."
    
    @patch('agent.OpenAI')
    def test_extract_structured_info_text_only(self, mock_openai):
        """Test extracting structured info from text only."""
        mock_client = Mock()
        mock_response = Mock()
        mock_choice = Mock()
        mock_message = Mock()
        mock_message.content = '{"time": "today", "location": "office"}'
        mock_choice.message = mock_message
        mock_response.choices = [mock_choice]
        mock_client.chat.completions.create.return_value = mock_response
        mock_openai.return_value = mock_client
        
        agent = AgentManager()
        
        result = agent.extract_structured_info("Today I studied machine learning in the office")
        
        assert '{"time": "today", "location": "office"}' in result
        mock_client.chat.completions.create.assert_called_once()
    
    @patch('agent.OpenAI')
    @patch('agent.Image.open')
    @patch('builtins.open', new_callable=mock_open, read_data=b"fake image data")
    def test_extract_structured_info_with_media(self, mock_file, mock_image, mock_openai):
        """Test extracting structured info with media."""
        mock_client = Mock()
        mock_response = Mock()
        mock_choice = Mock()
        mock_message = Mock()
        mock_message.content = '{"tags": ["image", "test"]}'
        mock_choice.message = mock_message
        mock_response.choices = [mock_choice]
        mock_client.chat.completions.create.return_value = mock_response
        mock_openai.return_value = mock_client
        
        # Mock PIL Image
        mock_img = Mock()
        mock_img.width = 800
        mock_img.height = 600
        mock_img.save = Mock()
        mock_image.return_value = mock_img
        
        agent = AgentManager()
        
        result = agent.extract_structured_info("Test image", ["test.jpg"])
        
        assert '{"tags": ["image", "test"]}' in result
        # Should use vision model
        call_args = mock_client.chat.completions.create.call_args
        assert call_args[1]["model"] == "mock-vision-model"
    
    @patch('agent.OpenAI')
    def test_extract_structured_info_error(self, mock_openai):
        """Test error handling in structured info extraction."""
        mock_client = Mock()
        mock_client.chat.completions.create.side_effect = Exception("API Error")
        mock_openai.return_value = mock_client
        
        agent = AgentManager()
        
        result = agent.extract_structured_info("test content")
        
        assert "error" in result
        assert "API Error" in result["error"]
    
    @patch('agent.OpenAI')
    @patch('agent.Image.open')
    @patch('builtins.open', new_callable=mock_open, read_data=b"fake image data")
    def test_analyze_media_content(self, mock_file, mock_image, mock_openai):
        """Test analyzing media content."""
        mock_client = Mock()
        mock_response = Mock()
        mock_choice = Mock()
        mock_message = Mock()
        mock_message.content = "This is a photo of a cat sitting on a table."
        mock_choice.message = mock_message
        mock_response.choices = [mock_choice]
        mock_client.chat.completions.create.return_value = mock_response
        mock_openai.return_value = mock_client
        
        # Mock PIL Image
        mock_img = Mock()
        mock_img.width = 800
        mock_img.height = 600
        mock_img.save = Mock()
        mock_image.return_value = mock_img
        
        agent = AgentManager()
        
        result = agent.analyze_media_content(["test1.jpg", "test2.png"])
        
        assert result == "This is a photo of a cat sitting on a table."
        mock_client.chat.completions.create.assert_called_once()
    
    @patch('agent.OpenAI')
    def test_analyze_media_content_empty(self, mock_openai):
        """Test analyzing empty media list."""
        agent = AgentManager()
        
        result = agent.analyze_media_content([])
        
        assert result == ""
    
    @patch('agent.OpenAI')
    def test_analyze_media_content_error(self, mock_openai):
        """Test error handling in media analysis."""
        mock_client = Mock()
        mock_client.chat.completions.create.side_effect = Exception("Vision API Error")
        mock_openai.return_value = mock_client
        
        agent = AgentManager()
        
        result = agent.analyze_media_content(["test.jpg"])
        
        assert "Media analysis failed" in result
        assert "Vision API Error" in result
    
    @patch('agent.Image.open')
    @patch('builtins.open', new_callable=mock_open, read_data=b"fake image data")
    def test_encode_image(self, mock_file, mock_image):
        """Test image encoding."""
        # Mock PIL Image
        mock_img = Mock()
        mock_img.width = 800
        mock_img.height = 600
        mock_buffer = Mock()
        mock_buffer.getvalue.return_value = b"encoded_image_data"
        mock_img.save = Mock()
        mock_image.return_value = mock_img
        
        agent = AgentManager()
        
        with patch('agent.io.BytesIO', return_value=mock_buffer), \
             patch('agent.base64.b64encode', return_value=b"base64_encoded") as mock_b64:
            
            result = agent._encode_image("test.jpg")
            
            assert result == "base64_encoded"
            mock_b64.assert_called_once_with(b"encoded_image_data")
    
    @patch('agent.Image.open')
    @patch('builtins.open', new_callable=mock_open, read_data=b"fake image data")
    def test_encode_large_image(self, mock_file, mock_image):
        """Test encoding large image (should be resized)."""
        # Mock large PIL Image
        mock_img = Mock()
        mock_img.width = 2048
        mock_img.height = 1536
        mock_img.thumbnail = Mock()
        mock_buffer = Mock()
        mock_buffer.getvalue.return_value = b"encoded_image_data"
        mock_img.save = Mock()
        mock_image.return_value = mock_img
        
        agent = AgentManager()
        
        with patch('agent.io.BytesIO', return_value=mock_buffer), \
             patch('agent.base64.b64encode', return_value=b"base64_encoded"):
            
            result = agent._encode_image("large_test.jpg")
            
            # Should call thumbnail to resize
            mock_img.thumbnail.assert_called_once()
            call_args = mock_img.thumbnail.call_args
            assert call_args[0][0] == (1024, 1024)  # Check size argument (first parameter)
            assert result == "base64_encoded"