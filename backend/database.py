import elasticsearch
from typing import Optional, List, Dict
import json
import os
import logging

logger = logging.getLogger(__name__)

class DatabaseManager:
    def __init__(self):
        # Initialize Elasticsearch client
        self.es_available = False
        self.es_client = None
        self.current_kb_id = None
        
        try:
            self.es_client = elasticsearch.Elasticsearch(
                hosts=["http://localhost:9200"],
                http_auth=("elastic", "changeme"),  # Default credentials, should be configurable
                timeout=30
            )
            # Test connection
            self.es_client.ping()
            self.es_available = True
            self.setup_indices()
            logger.info("Elasticsearch连接成功")
        except Exception as e:
            logger.warning(f"Elasticsearch连接失败: {e}")
            logger.warning("应用将在没有Elasticsearch的情况下运行，某些功能可能不可用")
    
    def setup_indices(self):
        """Setup Elasticsearch indices for knowledge bases and entries"""
        if not self.es_available:
            return
            
        try:
            # Create knowledge_bases index if it doesn't exist
            if not self.es_client.indices.exists(index="knowledge_bases"):
                self.es_client.indices.create(index="knowledge_bases", body={
                    "mappings": {
                        "properties": {
                            "id": {"type": "keyword"},
                            "name": {"type": "text"},
                            "description": {"type": "text"},
                            "created_at": {"type": "date"}
                        }
                    }
                })
            
            # Create knowledge_entries index if it doesn't exist
            if not self.es_client.indices.exists(index="knowledge_entries"):
                self.es_client.indices.create(index="knowledge_entries", body={
                    "mappings": {
                        "properties": {
                            "id": {"type": "keyword"},
                            "kb_id": {"type": "keyword"},
                            "content": {"type": "text"},
                            "location": {"type": "text"},
                            "coordinates": {"type": "geo_point"},
                            "image_paths": {"type": "keyword"},
                            "video_paths": {"type": "keyword"},
                            "created_at": {"type": "date"}
                        }
                    }
                })
        except Exception as e:
            logger.error(f"创建Elasticsearch索引失败: {e}")
            self.es_available = False
    
    def create_knowledge_base(self, kb_id: str, name: str, description: Optional[str] = None):
        """Create a new knowledge base"""
        if not self.es_available:
            logger.warning("Elasticsearch不可用，无法创建知识库")
            return False
            
        try:
            doc = {
                "id": kb_id,
                "name": name,
                "description": description,
                "created_at": "now"
            }
            self.es_client.index(index="knowledge_bases", id=kb_id, body=doc)
            return True
        except Exception as e:
            logger.error(f"创建知识库失败: {e}")
            return False
    
    def list_knowledge_bases(self) -> List[Dict]:
        """List all knowledge bases"""
        if not self.es_available:
            logger.warning("Elasticsearch不可用，返回默认知识库")
            return [{"id": "default", "name": "默认知识库", "description": "默认知识库（Elasticsearch不可用）"}]
            
        try:
            result = self.es_client.search(index="knowledge_bases", body={
                "query": {"match_all": {}},
                "size": 1000
            })
            return [hit["_source"] for hit in result["hits"]["hits"]]
        except Exception as e:
            logger.error(f"获取知识库列表失败: {e}")
            return []
    
    def delete_knowledge_base(self, kb_id: str):
        """Delete a knowledge base and all its entries"""
        if not self.es_available:
            logger.warning("Elasticsearch不可用，无法删除知识库")
            return False
            
        try:
            # Delete knowledge base
            self.es_client.delete(index="knowledge_bases", id=kb_id)
            
            # Delete all entries associated with this knowledge base
            self.es_client.delete_by_query(index="knowledge_entries", body={
                "query": {"term": {"kb_id": kb_id}}
            })
            return True
        except Exception as e:
            logger.error(f"删除知识库失败: {e}")
            return False
    
    def switch_knowledge_base(self, kb_id: str):
        """Switch current knowledge base"""
        self.current_kb_id = kb_id
    
    def add_knowledge_entry(self, entry_id: str, content: str, location: Optional[str] = None, 
                           coordinates: Optional[str] = None, image_paths: List[str] = None, 
                           video_paths: List[str] = None):
        """Add a new knowledge entry"""
        if not self.current_kb_id:
            raise Exception("No knowledge base selected")
            
        if not self.es_available:
            logger.warning("Elasticsearch不可用，无法添加知识条目")
            return False
        
        try:
            doc = {
                "id": entry_id,
                "kb_id": self.current_kb_id,
                "content": content,
                "location": location,
                "coordinates": coordinates,
                "image_paths": image_paths or [],
                "video_paths": video_paths or [],
                "created_at": "now"
            }
            self.es_client.index(index="knowledge_entries", id=entry_id, body=doc)
            return True
        except Exception as e:
            logger.error(f"添加知识条目失败: {e}")
            return False
    
    def get_references(self, entry_ids: List[str]) -> List[Dict]:
        """Get original references for entry IDs"""
        if not entry_ids:
            return []
            
        if not self.es_available:
            logger.warning("Elasticsearch不可用，无法获取引用")
            return []
        
        try:
            result = self.es_client.mget(index="knowledge_entries", body={
                "ids": entry_ids
            })
            return [doc["_source"] for doc in result["docs"] if doc.get("found")]
        except Exception as e:
            logger.error(f"获取引用失败: {e}")
            return []
    
    def get_entry_by_id(self, entry_id: str) -> Optional[Dict]:
        """Get a single knowledge entry by ID"""
        if not self.es_available:
            logger.warning("Elasticsearch不可用，无法获取知识条目")
            return None
            
        try:
            result = self.es_client.get(index="knowledge_entries", id=entry_id)
            return result["_source"]
        except Exception as e:
            logger.error(f"获取知识条目失败: {e}")
            return None
    
    def update_knowledge_entry(self, entry_id: str, content: str, 
                             location: Optional[str] = None, coordinates: Optional[str] = None):
        """Update an existing knowledge entry"""
        if not self.es_available:
            logger.warning("Elasticsearch不可用，无法更新知识条目")
            return False
            
        try:
            doc = {
                "content": content,
                "location": location,
                "coordinates": coordinates,
                "updated_at": "now"
            }
            
            # Remove None values
            doc = {k: v for k, v in doc.items() if v is not None}
            
            self.es_client.update(index="knowledge_entries", id=entry_id, body={
                "doc": doc
            })
            return True
        except Exception as e:
            logger.error(f"更新知识条目失败: {e}")
            return False
    
    def delete_knowledge_entry(self, entry_id: str):
        """Delete a knowledge entry"""
        if not self.es_available:
            logger.warning("Elasticsearch不可用，无法删除知识条目")
            return False
            
        try:
            self.es_client.delete(index="knowledge_entries", id=entry_id)
            return True
        except Exception as e:
            logger.error(f"删除知识条目失败: {e}")
            return False
    
    def list_knowledge_entries(self, skip: int = 0, limit: int = 50) -> List[Dict]:
        """List knowledge entries for current knowledge base"""
        if not self.current_kb_id:
            return []
            
        if not self.es_available:
            logger.warning("Elasticsearch不可用，返回空列表")
            return []
        
        try:
            result = self.es_client.search(index="knowledge_entries", body={
                "query": {"term": {"kb_id": self.current_kb_id}},
                "sort": [{"created_at": {"order": "desc"}}],
                "from": skip,
                "size": limit
            })
            
            entries = []
            for hit in result["hits"]["hits"]:
                entry = hit["_source"]
                entry["id"] = hit["_id"]  # Add the document ID
                entries.append(entry)
            
            return entries
        except Exception as e:
            logger.error(f"获取知识条目列表失败: {e}")
            return []