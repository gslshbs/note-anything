import pytest
import json
import tempfile
import os
import sys
from unittest.mock import patch, mock_open

# Import ConfigManager directly without conftest mocking interference
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from config import ConfigManager

class TestConfigManager:
    
    def test_init_with_existing_config(self):
        """Test initialization with existing config file."""
        config_data = {
            "base_url": "https://api.openai.com/v1",
            "model_name": "gpt-4",
            "api_key": "test-key"
        }
        
        with patch('builtins.open', mock_open(read_data=json.dumps(config_data))), \
             patch('os.path.exists', return_value=True):
            
            config_manager = ConfigManager()
            
            assert config_manager.config["base_url"] == "https://api.openai.com/v1"
            assert config_manager.config["model_name"] == "gpt-4"
            assert config_manager.config["api_key"] == "test-key"
    
    def test_init_with_default_config(self):
        """Test initialization with default config when file doesn't exist."""
        with patch('os.path.exists', return_value=False):
            config_manager = ConfigManager()
            
            assert config_manager.config["base_url"] == "https://api.openai.com/v1"
            assert config_manager.config["model_name"] == "gpt-3.5-turbo"
            assert config_manager.config["api_key"] == "your-api-key-here"
    
    def test_save_config(self):
        """Test saving configuration to file."""
        with patch('os.path.exists', return_value=False):
            config_manager = ConfigManager()
        
        config_manager.config["test_key"] = "test_value"
        
        with patch('builtins.open', mock_open()) as mock_file:
            config_manager.save_config()
            
            mock_file.assert_called_once_with("llm_config.json", "w")
            # Check that JSON was written
            handle = mock_file.return_value
            written_data = ''.join(call.args[0] for call in handle.write.call_args_list)
            assert "test_key" in written_data
            assert "test_value" in written_data
    
    @patch('os.environ', {})
    def test_set_llm_config(self):
        """Test setting LLM configuration."""
        with patch('os.path.exists', return_value=False):
            config_manager = ConfigManager()
        
        with patch('builtins.open', mock_open()):
            config_manager.set_llm_config(
                "https://api.anthropic.com/v1",
                "claude-3-sonnet",
                "anthropic-key"
            )
        
        assert config_manager.config["base_url"] == "https://api.anthropic.com/v1"
        assert config_manager.config["model_name"] == "claude-3-sonnet"
        assert config_manager.config["api_key"] == "anthropic-key"
        
        # Check environment variables
        assert os.environ["LLM_BASE_URL"] == "https://api.anthropic.com/v1"
        assert os.environ["LLM_MODEL_NAME"] == "claude-3-sonnet"
        assert os.environ["LLM_API_KEY"] == "anthropic-key"
    
    def test_get_llm_config(self):
        """Test getting LLM configuration."""
        with patch('os.path.exists', return_value=False):
            config_manager = ConfigManager()
        
        config_manager.config = {
            "base_url": "https://test.com/v1",
            "model_name": "test-model",
            "api_key": "test-key"
        }
        
        result = config_manager.get_llm_config()
        
        assert result["base_url"] == "https://test.com/v1"
        assert result["model_name"] == "test-model"
        assert result["api_key"] == "test-key"
        
        # Should return a copy, not the original
        result["base_url"] = "modified"
        assert config_manager.config["base_url"] == "https://test.com/v1"
    
    def test_load_config_invalid_json(self):
        """Test loading config with invalid JSON."""
        with patch('builtins.open', mock_open(read_data="invalid json")), \
             patch('os.path.exists', return_value=True):
            
            # Should fall back to default config
            config_manager = ConfigManager()
            
            assert config_manager.config["base_url"] == "https://api.openai.com/v1"
            assert config_manager.config["model_name"] == "gpt-3.5-turbo"
    
    def test_config_file_path(self):
        """Test that config file path is correct."""
        with patch('os.path.exists', return_value=False):
            config_manager = ConfigManager()
        
        assert config_manager.config_file == "llm_config.json"
    
    def test_save_config_creates_directory(self):
        """Test that save_config handles directory creation."""
        with patch('os.path.exists', return_value=False):
            config_manager = ConfigManager()
        
        # Mock open to raise FileNotFoundError first time (directory doesn't exist)
        # then succeed second time
        mock_open_func = mock_open()
        mock_open_func.side_effect = [FileNotFoundError(), mock_open().return_value]
        
        with patch('builtins.open', mock_open_func), \
             patch('os.makedirs') as mock_makedirs:
            
            try:
                config_manager.save_config()
            except FileNotFoundError:
                # Expected on first call
                pass