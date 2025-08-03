import os
import json
from typing import Dict, Any


class ConfigManager:
    def __init__(self, config_file: str = "llm_config.json"):
        self.config_file = config_file
        self.config = self.load_config()

    def load_config(self) -> Dict[str, Any]:
        """Load configuration from file or create default."""
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, 'r') as f:
                    return json.load(f)
            except (json.JSONDecodeError, IOError):
                pass
        
        # Default configuration
        return {
            "base_url": "https://api.openai.com/v1",
            "model_name": "gpt-3.5-turbo",
            "api_key": "your-api-key-here",
            "vision_model": "gpt-4-vision-preview"
        }

    def save_config(self) -> None:
        """Save configuration to file."""
        try:
            with open(self.config_file, 'w') as f:
                json.dump(self.config, f, indent=2)
        except IOError as e:
            print(f"Failed to save config: {e}")

    def set_llm_config(self, base_url: str, model_name: str, api_key: str) -> None:
        """Set LLM configuration and update environment variables."""
        self.config.update({
            "base_url": base_url,
            "model_name": model_name,
            "api_key": api_key
        })
        
        # Update environment variables
        os.environ["LLM_BASE_URL"] = base_url
        os.environ["LLM_MODEL_NAME"] = model_name
        os.environ["LLM_API_KEY"] = api_key
        
        self.save_config()

    def get_llm_config(self) -> Dict[str, Any]:
        """Get current LLM configuration."""
        return self.config.copy()


# Global config manager instance
config_manager = ConfigManager()