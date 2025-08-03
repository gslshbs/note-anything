from openai import OpenAI
from typing import List, Dict, Optional
import os
import base64
from PIL import Image
import io
import logging

logger = logging.getLogger(__name__)

class AgentManager:
    def __init__(self):
        # Initialize OpenAI client
        self.client = None
        self.model_name = os.getenv("LLM_MODEL_NAME", "gpt-3.5-turbo")
        self.vision_model = os.getenv("VISION_MODEL_NAME", "gpt-4-vision-preview")
        
        try:
            api_key = os.getenv("LLM_API_KEY", "your-api-key-here")
            base_url = os.getenv("LLM_BASE_URL", "https://api.openai.com/v1")
            
            # Only initialize client when API key is not the default value
            if api_key != "your-api-key-here":
                self.client = OpenAI(
                    base_url=base_url,
                    api_key=api_key
                )
                logger.info("OpenAI client initialized successfully")
            else:
                logger.warning("No valid LLM API key configured, application will run without LLM functionality")
        except Exception as e:
            logger.error(f"OpenAI client initialization failed: {e}")
            logger.warning("Application will run without LLM functionality")
    
    def generate_concise_response(self, query: str, relevant_entries: List[Dict]) -> str:
        """Generate concise response using LLM"""
        if not self.client:
            logger.warning("OpenAI client unavailable, returning context-based simple response")
            # Format the context from relevant entries
            context = "\n".join([entry.get("content", "") if isinstance(entry, dict) else entry for entry in relevant_entries])
            if context.strip():
                return f"Based on your notes, found the following relevant information:\n\n{context[:500]}..."
            else:
                return "Sorry, no relevant note content found."
        
        try:
            # Format the context from relevant entries
            context = "\n".join([entry.get("content", "") if isinstance(entry, dict) else entry for entry in relevant_entries])
            
            # Create prompt for LLM
            prompt = f"""
            Based on the following context, please provide a concise answer to the query.
            
            Context:
            {context}
            
            Query: {query}
            
            Please provide a clear and concise response, and reference the relevant parts of the context.
            """
            
            # Call LLM API
            response = self.client.chat.completions.create(
                model=self.model_name,
                messages=[
                    {"role": "system", "content": "You are a helpful assistant that provides concise answers based on personal notes."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=500,
                temperature=0.7
            )
            
            return response.choices[0].message.content
        except Exception as e:
            logger.error(f"Failed to generate response: {e}")
            # Fallback response
            context = "\n".join([entry.get("content", "") if isinstance(entry, dict) else entry for entry in relevant_entries])
            if context.strip():
                return f"Based on your notes, found the following relevant information:\n\n{context[:500]}..."
            else:
                return "Sorry, an error occurred while processing your query."
    
    def extract_structured_info(self, content: str, media_paths: List[str] = None) -> Dict:
        """Extract structured information from content and media using LLM/VLM"""
        messages = [
            {"role": "system", "content": "You are an information extraction assistant that can extract structured information from text and images. Please return the extracted information in JSON format, including: time, location, people, events, emotions, tags, etc."}
        ]
        
        # Process text content
        text_prompt = f"""
        Please extract structured information from the following content:
        {content}
        
        Please return in JSON format, including the following fields (if available):
        {{
            "time": "extracted time information",
            "location": "extracted location information", 
            "people": ["list of related people"],
            "event": "main event description",
            "emotion": "emotional tendency",
            "tags": ["list of related tags"],
            "summary": "content summary"
        }}
        """
        
        user_message = {"role": "user", "content": text_prompt}
        
        # Add image analysis if media files are provided
        if media_paths:
            content_parts = [{"type": "text", "text": text_prompt}]
            
            for media_path in media_paths[:3]:  # Limit to first 3 images
                if media_path.lower().endswith(('.png', '.jpg', '.jpeg', '.gif', '.bmp')):
                    try:
                        image_data = self._encode_image(media_path)
                        content_parts.append({
                            "type": "image_url",
                            "image_url": {"url": f"data:image/jpeg;base64,{image_data}"}
                        })
                    except Exception as e:
                        print(f"Error processing image {media_path}: {e}")
            
            user_message["content"] = content_parts
            
        messages.append(user_message)
        
        if not self.client:
            logger.warning("OpenAI client unavailable, returning basic structured information")
            return {
                "time": "",
                "location": "",
                "people": [],
                "event": content[:100] + "..." if len(content) > 100 else content,
                "emotion": "",
                "tags": [],
                "summary": content[:200] + "..." if len(content) > 200 else content
            }
        
        try:
            response = self.client.chat.completions.create(
                model=self.vision_model if media_paths else self.model_name,
                messages=messages,
                max_tokens=1000,
                temperature=0.3
            )
            return response.choices[0].message.content
        except Exception as e:
            logger.error(f"Structured information extraction failed: {e}")
            return {
                "time": "",
                "location": "",
                "people": [],
                "event": content[:100] + "..." if len(content) > 100 else content,
                "emotion": "",
                "tags": [],
                "summary": content[:200] + "..." if len(content) > 200 else content,
                "error": str(e)
            }
    
    def _encode_image(self, image_path: str) -> str:
        """Encode image to base64"""
        with open(image_path, "rb") as image_file:
            # Resize image if too large
            img = Image.open(image_file)
            if img.width > 1024 or img.height > 1024:
                img.thumbnail((1024, 1024), Image.Resampling.LANCZOS)
            
            buffer = io.BytesIO()
            img.save(buffer, format="JPEG", quality=85)
            return base64.b64encode(buffer.getvalue()).decode()
    
    def analyze_media_content(self, media_paths: List[str]) -> str:
        """Analyze media content using vision model"""
        if not media_paths:
            return ""
            
        if not self.client:
            logger.warning("OpenAI client unavailable, cannot analyze media content")
            return f"Detected {len(media_paths)} media files, but unable to perform content analysis."
            
        content_parts = [{"type": "text", "text": "Please describe the content in the images in detail, including scenes, objects, text, and other information."}]
        
        for media_path in media_paths[:5]:  # Limit to first 5 images
            if media_path.lower().endswith(('.png', '.jpg', '.jpeg', '.gif', '.bmp')):
                try:
                    image_data = self._encode_image(media_path)
                    content_parts.append({
                        "type": "image_url", 
                        "image_url": {"url": f"data:image/jpeg;base64,{image_data}"}
                    })
                except Exception as e:
                    logger.error(f"Failed to process image {media_path}: {e}")
        
        try:
            response = self.client.chat.completions.create(
                model=self.vision_model,
                messages=[
                    {"role": "system", "content": "You are a professional image analysis assistant capable of describing image content in detail."},
                    {"role": "user", "content": content_parts}
                ],
                max_tokens=500,
                temperature=0.3
            )
            return response.choices[0].message.content
        except Exception as e:
            logger.error(f"Media analysis failed: {e}")
            return f"Detected {len(media_paths)} media files, but analysis failed: {str(e)}"
