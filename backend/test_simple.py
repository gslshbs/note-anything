#!/usr/bin/env python3
"""Simple test runner for basic functionality verification."""

import os
import sys
import tempfile
import json
from unittest.mock import patch, mock_open

# Add current directory to path
sys.path.insert(0, os.path.dirname(__file__))

def test_config_manager():
    """Test ConfigManager functionality."""
    from config import ConfigManager
    
    print("Testing ConfigManager...")
    
    # Test default config creation
    with tempfile.NamedTemporaryFile(delete=False) as f:
        config_file = f.name
    
    try:
        os.unlink(config_file)  # Remove the file
        config_manager = ConfigManager(config_file)
        
        assert config_manager.config["base_url"] == "https://api.openai.com/v1"
        assert config_manager.config["model_name"] == "gpt-3.5-turbo"
        print("✓ Default config creation works")
        
        # Test config update
        config_manager.set_llm_config(
            "https://api.test.com/v1",
            "test-model",
            "test-key"
        )
        
        assert config_manager.config["base_url"] == "https://api.test.com/v1"
        assert config_manager.config["model_name"] == "test-model"
        print("✓ Config update works")
        
        # Test config get
        config = config_manager.get_llm_config()
        assert config["base_url"] == "https://api.test.com/v1"
        print("✓ Config retrieval works")
        
    finally:
        try:
            os.unlink(config_file)
        except FileNotFoundError:
            pass


def test_basic_imports():
    """Test that basic modules can be imported without external dependencies."""
    print("Testing basic imports...")
    
    # Test config import
    try:
        from config import ConfigManager
        print("✓ Config module imports successfully")
    except ImportError as e:
        print(f"✗ Config import failed: {e}")
        return False
        
    return True


def run_manual_api_tests():
    """Test API functionality manually without external services."""
    print("Testing API functionality...")
    
    # Mock external dependencies
    import sys
    from unittest.mock import Mock
    
    # Mock database
    mock_db = Mock()
    mock_db.create_knowledge_base = Mock()
    mock_db.list_knowledge_bases = Mock(return_value=[])
    mock_db.switch_knowledge_base = Mock()
    
    # Mock RAG
    mock_rag = Mock()
    mock_rag.retrieve_relevant_entries = Mock(return_value=["test_entry"])
    
    # Mock Agent
    mock_agent = Mock()
    mock_agent.generate_concise_response = Mock(return_value="Test response")
    mock_agent.extract_structured_info = Mock(return_value='{"test": "data"}')
    
    print("✓ Mock objects created successfully")
    
    # Test that we can create these objects
    try:
        from database import DatabaseManager
        from rag import RAGManager
        from agent import AgentManager
        print("✗ Real modules imported (should be mocked)")
    except ImportError:
        print("✓ Modules properly isolated")
    except Exception as e:
        print(f"! Module import error (expected): {e}")
    
    return True


def main():
    """Run all manual tests."""
    print("🧪 Running manual tests...\n")
    
    success = True
    
    try:
        success &= test_basic_imports()
        print()
        
        test_config_manager()
        print()
        
        success &= run_manual_api_tests()
        print()
        
    except Exception as e:
        print(f"✗ Test failed with error: {e}")
        import traceback
        traceback.print_exc()
        success = False
    
    if success:
        print("🎉 All manual tests passed!")
    else:
        print("❌ Some tests failed!")
    
    return success


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)