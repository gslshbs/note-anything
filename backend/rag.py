import chromadb
from typing import List, Dict
import uuid
import logging

logger = logging.getLogger(__name__)

class RAGManager:
    def __init__(self):
        # Initialize Chroma client with new API
        try:
            self.chroma_client = chromadb.PersistentClient(path="./chroma_db")
            self.current_kb_collection = None
            self.current_kb_id = None
            logger.info("ChromaDB client initialized successfully")
        except Exception as e:
            logger.error(f"ChromaDB client initialization failed: {e}")
            self.chroma_client = None
    
    def switch_knowledge_base(self, kb_id: str):
        """Switch current knowledge base collection in Chroma"""
        self.current_kb_id = kb_id
        
        if not self.chroma_client:
            logger.warning("ChromaDB client unavailable, cannot switch knowledge base")
            return False
            
        try:
            self.current_kb_collection = self.chroma_client.get_collection(name=kb_id)
            return True
        except:
            try:
                # Create collection if it doesn't exist
                self.current_kb_collection = self.chroma_client.create_collection(name=kb_id)
                return True
            except Exception as e:
                logger.error(f"Failed to create knowledge base collection: {e}")
                return False
    
    def delete_knowledge_base(self, kb_id: str):
        """Delete knowledge base collection from Chroma"""
        if not self.chroma_client:
            logger.warning("ChromaDB client unavailable, cannot delete knowledge base")
            return False
            
        try:
            self.chroma_client.delete_collection(name=kb_id)
            return True
        except Exception as e:
            logger.error(f"Failed to delete knowledge base collection: {e}")
            return False
    
    def add_knowledge_entry(self, entry_id: str, content: str):
        """Add knowledge entry to vector database"""
        if not self.chroma_client:
            logger.warning("ChromaDB client unavailable, cannot add knowledge entry")
            return False
            
        if not self.current_kb_collection:
            logger.warning("No knowledge base collection selected")
            return False
        
        try:
            # Add document to collection
            self.current_kb_collection.add(
                documents=[content],
                ids=[entry_id]
            )
            return True
        except Exception as e:
            logger.error(f"Failed to add knowledge entry: {e}")
            return False
    
    def retrieve_relevant_entries(self, query: str, n_results: int = 5) -> List[str]:
        """Retrieve relevant entries from vector database"""
        if not self.chroma_client:
            logger.warning("ChromaDB client unavailable, cannot retrieve knowledge entries")
            return []
            
        if not self.current_kb_collection:
            logger.warning("No knowledge base collection selected")
            return []
        
        try:
            # Perform similarity search
            results = self.current_kb_collection.query(
                query_texts=[query],
                n_results=n_results
            )
            
            # Return IDs of relevant entries
            return results["ids"][0] if results["ids"] else []
        except Exception as e:
            logger.error(f"Failed to retrieve knowledge entries: {e}")
            return []
    
    def update_knowledge_entry(self, entry_id: str, content: str):
        """Update knowledge entry in vector database"""
        if not self.chroma_client:
            logger.warning("ChromaDB client unavailable, cannot update knowledge entry")
            return False
            
        if not self.current_kb_collection:
            logger.warning("No knowledge base collection selected")
            return False
        
        try:
            # Delete existing entry
            self.current_kb_collection.delete(ids=[entry_id])
        except:
            pass  # Entry might not exist
        
        try:
            # Add updated entry
            self.current_kb_collection.add(
                documents=[content],
                ids=[entry_id]
            )
            return True
        except Exception as e:
            logger.error(f"Failed to update knowledge entry: {e}")
            return False
    
    def delete_knowledge_entry(self, entry_id: str):
        """Delete knowledge entry from vector database"""
        if not self.chroma_client:
            logger.warning("ChromaDB client unavailable, cannot delete knowledge entry")
            return False
            
        if not self.current_kb_collection:
            logger.warning("No knowledge base collection selected")
            return False
        
        try:
            self.current_kb_collection.delete(ids=[entry_id])
            return True
        except Exception as e:
            logger.error(f"Failed to delete knowledge entry: {e}")
            return False