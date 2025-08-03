from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import uvicorn
import os
import uuid
from typing import Optional, List
from pydantic import BaseModel
import json
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

from database_sqlite import SQLiteDatabaseManager
from rag import RAGManager
from agent import AgentManager
from config import ConfigManager

app = FastAPI(title="Personal Notes AI System")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize managers
db_manager = SQLiteDatabaseManager()
rag_manager = RAGManager()
agent_manager = AgentManager()
config_manager = ConfigManager()

# Create directories for media storage
MEDIA_DIR = "media"
os.makedirs(MEDIA_DIR, exist_ok=True)

# Serve media files
app.mount("/media", StaticFiles(directory=MEDIA_DIR), name="media")

# Add a health check endpoint
@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "ok", "message": "Personal Notes AI System is running"}

# Models
class KnowledgeBaseCreate(BaseModel):
    name: str
    description: Optional[str] = None

class KnowledgeEntryCreate(BaseModel):
    content: str
    location: Optional[str] = None
    coordinates: Optional[str] = None

class QueryRequest(BaseModel):
    query: str

class LLMConfig(BaseModel):
    base_url: str
    model_name: str
    api_key: str

class KnowledgeUpdateRequest(BaseModel):
    entry_id: str
    content: str
    location: Optional[str] = None
    coordinates: Optional[str] = None

# Knowledge Base Management
@app.post("/api/knowledge-bases")
async def create_knowledge_base(kb: KnowledgeBaseCreate):
    """Create a new knowledge base"""
    try:
        kb_id = str(uuid.uuid4())
        db_manager.create_knowledge_base(kb_id, kb.name, kb.description)
        return {"id": kb_id, "name": kb.name, "description": kb.description}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/knowledge-bases")
async def list_knowledge_bases():
    """List all knowledge bases"""
    try:
        return db_manager.list_knowledge_bases()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/api/knowledge-bases/{kb_id}")
async def delete_knowledge_base(kb_id: str):
    """Delete a knowledge base"""
    try:
        db_manager.delete_knowledge_base(kb_id)
        rag_manager.delete_knowledge_base(kb_id)
        return {"message": "Knowledge base deleted successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/knowledge-bases/switch")
async def switch_knowledge_base(request: dict):
    """Switch current knowledge base"""
    try:
        kb_id = request.get("kb_id")
        if not kb_id:
            raise HTTPException(status_code=400, detail="kb_id is required")
            
        db_manager.switch_knowledge_base(kb_id)
        rag_manager.switch_knowledge_base(kb_id)
        return {"message": "Knowledge base switched successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Knowledge Entry Management
@app.post("/api/knowledge")
async def add_knowledge_entry(
    content: str = Form(...),
    location: Optional[str] = Form(None),
    coordinates: Optional[str] = Form(None),
    images: List[UploadFile] = File(default=[]),
    videos: List[UploadFile] = File(default=[])
):
    """Add a new knowledge entry with optional media files"""
    try:
        # Save media files
        image_paths = []
        video_paths = []
        
        for image in images:
            if image.filename:
                file_id = str(uuid.uuid4())
                file_path = os.path.join(MEDIA_DIR, f"{file_id}_{image.filename}")
                with open(file_path, "wb") as buffer:
                    buffer.write(await image.read())
                image_paths.append(file_path)
        
        for video in videos:
            if video.filename:
                file_id = str(uuid.uuid4())
                file_path = os.path.join(MEDIA_DIR, f"{file_id}_{video.filename}")
                with open(file_path, "wb") as buffer:
                    buffer.write(await video.read())
                video_paths.append(file_path)
        
        # Analyze media content using vision model
        media_description = ""
        if image_paths:
            media_description = agent_manager.analyze_media_content(image_paths)
        
        # Extract structured information from content and media
        all_media_paths = image_paths + video_paths
        structured_info = agent_manager.extract_structured_info(content, all_media_paths)
        
        # Combine original content with media analysis
        enhanced_content = content
        if media_description:
            enhanced_content += f"\n\n[Image Analysis]: {media_description}"
        if structured_info and isinstance(structured_info, str):
            enhanced_content += f"\n\n[Structured Info]: {structured_info}"
        
        # Add knowledge entry to database
        entry_id = str(uuid.uuid4())
        db_manager.add_knowledge_entry(entry_id, enhanced_content, location, coordinates, image_paths, video_paths)
        
        # Add to vector database with enhanced content
        rag_manager.add_knowledge_entry(entry_id, enhanced_content)
        
        return {
            "id": entry_id, 
            "message": "Knowledge entry added successfully",
            "enhanced_content": enhanced_content,
            "structured_info": structured_info
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Knowledge Query
@app.post("/api/query")
async def query_knowledge(request: QueryRequest):
    """Query knowledge base and return concise response with references"""
    try:
        # Retrieve relevant entries
        relevant_entry_ids = rag_manager.retrieve_relevant_entries(request.query)
        
        # Get original references
        references = db_manager.get_references(relevant_entry_ids)
        
        # Generate concise response using LLM
        concise_response = agent_manager.generate_concise_response(request.query, references)
        
        return {
            "query": request.query,
            "response": concise_response,
            "references": references
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Knowledge Update and Correction
@app.put("/api/knowledge/{entry_id}")
async def update_knowledge_entry(entry_id: str, request: KnowledgeUpdateRequest):
    """Update an existing knowledge entry"""
    try:
        # Get existing entry
        existing_entry = db_manager.get_entry_by_id(entry_id)
        if not existing_entry:
            raise HTTPException(status_code=404, detail="Knowledge entry not found")
        
        # Prepare enhanced content with AI analysis
        enhanced_content = request.content
        structured_info = agent_manager.extract_structured_info(request.content)
        
        if structured_info and isinstance(structured_info, str):
            enhanced_content += f"\n\n[Structured Info]: {structured_info}"
        
        # Update in database
        db_manager.update_knowledge_entry(
            entry_id, 
            enhanced_content, 
            request.location, 
            request.coordinates
        )
        
        # Update in vector database
        rag_manager.update_knowledge_entry(entry_id, enhanced_content)
        
        return {
            "id": entry_id,
            "message": "Knowledge entry updated successfully",
            "enhanced_content": enhanced_content,
            "structured_info": structured_info
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/knowledge/{entry_id}")
async def get_knowledge_entry(entry_id: str):
    """Get a specific knowledge entry"""
    try:
        entry = db_manager.get_entry_by_id(entry_id)
        if not entry:
            raise HTTPException(status_code=404, detail="Knowledge entry not found")
        return entry
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/api/knowledge/{entry_id}")
async def delete_knowledge_entry(entry_id: str):
    """Delete a knowledge entry"""
    try:
        # Delete from database
        db_manager.delete_knowledge_entry(entry_id)
        
        # Delete from vector database
        rag_manager.delete_knowledge_entry(entry_id)
        
        return {"message": "Knowledge entry deleted successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/knowledge")
async def list_knowledge_entries(skip: int = 0, limit: int = 50):
    """List knowledge entries for current knowledge base"""
    try:
        entries = db_manager.list_knowledge_entries(skip, limit)
        return entries
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# LLM Configuration
@app.post("/api/llm-config")
async def set_llm_config(config: LLMConfig):
    """Set LLM configuration"""
    try:
        config_manager.set_llm_config(config.base_url, config.model_name, config.api_key)
        return {"message": "LLM configuration updated successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/llm-config")
async def get_llm_config():
    """Get current LLM configuration"""
    try:
        config = config_manager.get_llm_config()
        return config
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Serve frontend static files - this should be last to avoid conflicts with API routes
app.mount("/", StaticFiles(directory="../frontend/build", html=True), name="frontend")

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
