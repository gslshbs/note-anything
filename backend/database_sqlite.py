import sqlite3
import json
import os
import logging
from typing import Optional, List, Dict
from datetime import datetime
import threading

logger = logging.getLogger(__name__)

class SQLiteDatabaseManager:
    """轻量化的SQLite数据库管理器，替代Elasticsearch存储非向量数据"""
    
    def __init__(self, db_path: str = "note_anything.db"):
        self.db_path = db_path
        self.current_kb_id = None
        self._local = threading.local()
        
        # 初始化数据库
        self._init_database()
        logger.info(f"SQLite数据库初始化成功: {db_path}")
    
    def _get_connection(self):
        """获取线程本地的数据库连接"""
        if not hasattr(self._local, 'connection'):
            self._local.connection = sqlite3.connect(self.db_path, check_same_thread=False)
            self._local.connection.row_factory = sqlite3.Row  # 启用字典式访问
        return self._local.connection
    
    def _init_database(self):
        """初始化数据库表结构"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        try:
            # 创建知识库表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS knowledge_bases (
                    id TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    description TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # 创建知识条目表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS knowledge_entries (
                    id TEXT PRIMARY KEY,
                    kb_id TEXT NOT NULL,
                    content TEXT NOT NULL,
                    location TEXT,
                    coordinates TEXT,
                    image_paths TEXT,  -- JSON格式存储数组
                    video_paths TEXT,  -- JSON格式存储数组
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (kb_id) REFERENCES knowledge_bases (id) ON DELETE CASCADE
                )
            ''')
            
            # 创建索引以提高查询性能
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_entries_kb_id ON knowledge_entries(kb_id)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_entries_created_at ON knowledge_entries(created_at)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_entries_content ON knowledge_entries(content)')
            
            # 创建全文搜索虚拟表（SQLite FTS5）
            cursor.execute('''
                CREATE VIRTUAL TABLE IF NOT EXISTS knowledge_entries_fts USING fts5(
                    entry_id,
                    content,
                    location
                )
            ''')
            
            # 创建触发器以保持FTS表同步
            cursor.execute('''
                CREATE TRIGGER IF NOT EXISTS knowledge_entries_ai AFTER INSERT ON knowledge_entries BEGIN
                    INSERT INTO knowledge_entries_fts(entry_id, content, location) 
                    VALUES (new.id, new.content, COALESCE(new.location, ''));
                END
            ''')
            
            cursor.execute('''
                CREATE TRIGGER IF NOT EXISTS knowledge_entries_ad AFTER DELETE ON knowledge_entries BEGIN
                    DELETE FROM knowledge_entries_fts WHERE entry_id = old.id;
                END
            ''')
            
            cursor.execute('''
                CREATE TRIGGER IF NOT EXISTS knowledge_entries_au AFTER UPDATE ON knowledge_entries BEGIN
                    DELETE FROM knowledge_entries_fts WHERE entry_id = old.id;
                    INSERT INTO knowledge_entries_fts(entry_id, content, location) 
                    VALUES (new.id, new.content, COALESCE(new.location, ''));
                END
            ''')
            
            conn.commit()
            logger.info("数据库表结构初始化完成")
            
        except Exception as e:
            logger.error(f"初始化数据库失败: {e}")
            conn.rollback()
            raise
    
    def create_knowledge_base(self, kb_id: str, name: str, description: Optional[str] = None) -> bool:
        """创建新的知识库"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                INSERT INTO knowledge_bases (id, name, description)
                VALUES (?, ?, ?)
            ''', (kb_id, name, description))
            conn.commit()
            logger.info(f"创建知识库成功: {kb_id}")
            return True
        except sqlite3.IntegrityError:
            logger.warning(f"知识库已存在: {kb_id}")
            return False
        except Exception as e:
            logger.error(f"创建知识库失败: {e}")
            conn.rollback()
            return False
    
    def list_knowledge_bases(self) -> List[Dict]:
        """列出所有知识库"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                SELECT id, name, description, created_at, updated_at
                FROM knowledge_bases
                ORDER BY created_at DESC
            ''')
            
            results = []
            for row in cursor.fetchall():
                results.append({
                    "id": row["id"],
                    "name": row["name"],
                    "description": row["description"],
                    "created_at": row["created_at"],
                    "updated_at": row["updated_at"]
                })
            
            return results
        except Exception as e:
            logger.error(f"获取知识库列表失败: {e}")
            return []
    
    def delete_knowledge_base(self, kb_id: str) -> bool:
        """删除知识库及其所有条目"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        try:
            # SQLite的外键约束会自动删除相关的知识条目
            cursor.execute('DELETE FROM knowledge_bases WHERE id = ?', (kb_id,))
            conn.commit()
            
            deleted_count = cursor.rowcount
            if deleted_count > 0:
                logger.info(f"删除知识库成功: {kb_id}")
                return True
            else:
                logger.warning(f"知识库不存在: {kb_id}")
                return False
        except Exception as e:
            logger.error(f"删除知识库失败: {e}")
            conn.rollback()
            return False
    
    def switch_knowledge_base(self, kb_id: str):
        """切换当前知识库"""
        self.current_kb_id = kb_id
        logger.info(f"切换到知识库: {kb_id}")
    
    def add_knowledge_entry(self, entry_id: str, content: str, location: Optional[str] = None,
                           coordinates: Optional[str] = None, image_paths: List[str] = None,
                           video_paths: List[str] = None) -> bool:
        """添加新的知识条目"""
        if not self.current_kb_id:
            raise Exception("未选择知识库")
        
        conn = self._get_connection()
        cursor = conn.cursor()
        
        try:
            # 将列表转换为JSON字符串存储
            image_paths_json = json.dumps(image_paths or [])
            video_paths_json = json.dumps(video_paths or [])
            
            cursor.execute('''
                INSERT INTO knowledge_entries 
                (id, kb_id, content, location, coordinates, image_paths, video_paths)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (entry_id, self.current_kb_id, content, location, coordinates,
                  image_paths_json, video_paths_json))
            
            conn.commit()
            logger.info(f"添加知识条目成功: {entry_id}")
            return True
        except sqlite3.IntegrityError:
            logger.warning(f"知识条目已存在: {entry_id}")
            return False
        except Exception as e:
            logger.error(f"添加知识条目失败: {e}")
            conn.rollback()
            return False
    
    def get_references(self, entry_ids: List[str]) -> List[Dict]:
        """根据条目ID获取原始引用"""
        if not entry_ids:
            return []
        
        conn = self._get_connection()
        cursor = conn.cursor()
        
        try:
            # 构建IN查询的占位符
            placeholders = ','.join('?' * len(entry_ids))
            cursor.execute(f'''
                SELECT id, kb_id, content, location, coordinates, 
                       image_paths, video_paths, created_at, updated_at
                FROM knowledge_entries
                WHERE id IN ({placeholders})
            ''', entry_ids)
            
            results = []
            for row in cursor.fetchall():
                entry = {
                    "id": row["id"],
                    "kb_id": row["kb_id"],
                    "content": row["content"],
                    "location": row["location"],
                    "coordinates": row["coordinates"],
                    "image_paths": json.loads(row["image_paths"]) if row["image_paths"] else [],
                    "video_paths": json.loads(row["video_paths"]) if row["video_paths"] else [],
                    "created_at": row["created_at"],
                    "updated_at": row["updated_at"]
                }
                results.append(entry)
            
            return results
        except Exception as e:
            logger.error(f"获取引用失败: {e}")
            return []
    
    def get_entry_by_id(self, entry_id: str) -> Optional[Dict]:
        """根据ID获取单个知识条目"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                SELECT id, kb_id, content, location, coordinates,
                       image_paths, video_paths, created_at, updated_at
                FROM knowledge_entries
                WHERE id = ?
            ''', (entry_id,))
            
            row = cursor.fetchone()
            if row:
                return {
                    "id": row["id"],
                    "kb_id": row["kb_id"],
                    "content": row["content"],
                    "location": row["location"],
                    "coordinates": row["coordinates"],
                    "image_paths": json.loads(row["image_paths"]) if row["image_paths"] else [],
                    "video_paths": json.loads(row["video_paths"]) if row["video_paths"] else [],
                    "created_at": row["created_at"],
                    "updated_at": row["updated_at"]
                }
            return None
        except Exception as e:
            logger.error(f"获取知识条目失败: {e}")
            return None
    
    def update_knowledge_entry(self, entry_id: str, content: str,
                             location: Optional[str] = None, coordinates: Optional[str] = None) -> bool:
        """更新知识条目"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        try:
            # 构建动态更新语句
            update_fields = ["content = ?", "updated_at = CURRENT_TIMESTAMP"]
            params = [content]
            
            if location is not None:
                update_fields.append("location = ?")
                params.append(location)
            
            if coordinates is not None:
                update_fields.append("coordinates = ?")
                params.append(coordinates)
            
            params.append(entry_id)
            
            cursor.execute(f'''
                UPDATE knowledge_entries
                SET {", ".join(update_fields)}
                WHERE id = ?
            ''', params)
            
            conn.commit()
            
            if cursor.rowcount > 0:
                logger.info(f"更新知识条目成功: {entry_id}")
                return True
            else:
                logger.warning(f"知识条目不存在: {entry_id}")
                return False
        except Exception as e:
            logger.error(f"更新知识条目失败: {e}")
            conn.rollback()
            return False
    
    def delete_knowledge_entry(self, entry_id: str) -> bool:
        """删除知识条目"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('DELETE FROM knowledge_entries WHERE id = ?', (entry_id,))
            conn.commit()
            
            if cursor.rowcount > 0:
                logger.info(f"删除知识条目成功: {entry_id}")
                return True
            else:
                logger.warning(f"知识条目不存在: {entry_id}")
                return False
        except Exception as e:
            logger.error(f"删除知识条目失败: {e}")
            conn.rollback()
            return False
    
    def list_knowledge_entries(self, skip: int = 0, limit: int = 50) -> List[Dict]:
        """列出当前知识库的知识条目"""
        if not self.current_kb_id:
            return []
        
        conn = self._get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                SELECT id, kb_id, content, location, coordinates,
                       image_paths, video_paths, created_at, updated_at
                FROM knowledge_entries
                WHERE kb_id = ?
                ORDER BY created_at DESC
                LIMIT ? OFFSET ?
            ''', (self.current_kb_id, limit, skip))
            
            results = []
            for row in cursor.fetchall():
                entry = {
                    "id": row["id"],
                    "kb_id": row["kb_id"],
                    "content": row["content"],
                    "location": row["location"],
                    "coordinates": row["coordinates"],
                    "image_paths": json.loads(row["image_paths"]) if row["image_paths"] else [],
                    "video_paths": json.loads(row["video_paths"]) if row["video_paths"] else [],
                    "created_at": row["created_at"],
                    "updated_at": row["updated_at"]
                }
                results.append(entry)
            
            return results
        except Exception as e:
            logger.error(f"获取知识条目列表失败: {e}")
            return []
    
    def search_entries(self, query: str, limit: int = 20) -> List[Dict]:
        """使用全文搜索查找相关条目"""
        if not self.current_kb_id:
            return []
        
        conn = self._get_connection()
        cursor = conn.cursor()
        
        try:
            # 先尝试使用FTS5进行全文搜索
            try:
                cursor.execute('''
                    SELECT ke.id, ke.kb_id, ke.content, ke.location, ke.coordinates,
                           ke.image_paths, ke.video_paths, ke.created_at, ke.updated_at
                    FROM knowledge_entries_fts fts
                    JOIN knowledge_entries ke ON fts.entry_id = ke.id
                    WHERE fts MATCH ? AND ke.kb_id = ?
                    ORDER BY bm25(fts)
                    LIMIT ?
                ''', (query, self.current_kb_id, limit))
                
                results = cursor.fetchall()
                if results:
                    entries = []
                    for row in results:
                        entry = {
                            "id": row["id"],
                            "kb_id": row["kb_id"],
                            "content": row["content"],
                            "location": row["location"],
                            "coordinates": row["coordinates"],
                            "image_paths": json.loads(row["image_paths"]) if row["image_paths"] else [],
                            "video_paths": json.loads(row["video_paths"]) if row["video_paths"] else [],
                            "created_at": row["created_at"],
                            "updated_at": row["updated_at"]
                        }
                        entries.append(entry)
                    return entries
            except Exception as fts_error:
                logger.warning(f"FTS5搜索失败，使用LIKE搜索: {fts_error}")
            
            # 如果FTS5失败，使用LIKE进行简单搜索
            cursor.execute('''
                SELECT id, kb_id, content, location, coordinates,
                       image_paths, video_paths, created_at, updated_at
                FROM knowledge_entries
                WHERE kb_id = ? AND (content LIKE ? OR location LIKE ?)
                ORDER BY created_at DESC
                LIMIT ?
            ''', (self.current_kb_id, f'%{query}%', f'%{query}%', limit))
            
            results = []
            for row in cursor.fetchall():
                entry = {
                    "id": row["id"],
                    "kb_id": row["kb_id"],
                    "content": row["content"],
                    "location": row["location"],
                    "coordinates": row["coordinates"],
                    "image_paths": json.loads(row["image_paths"]) if row["image_paths"] else [],
                    "video_paths": json.loads(row["video_paths"]) if row["video_paths"] else [],
                    "created_at": row["created_at"],
                    "updated_at": row["updated_at"]
                }
                results.append(entry)
            
            return results
        except Exception as e:
            logger.error(f"搜索失败: {e}")
            return []
    
    def get_stats(self) -> Dict:
        """获取数据库统计信息"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        try:
            # 获取知识库数量
            cursor.execute('SELECT COUNT(*) as count FROM knowledge_bases')
            kb_count = cursor.fetchone()["count"]
            
            # 获取知识条目数量
            cursor.execute('SELECT COUNT(*) as count FROM knowledge_entries')
            entry_count = cursor.fetchone()["count"]
            
            # 获取当前知识库的条目数量
            current_kb_entry_count = 0
            if self.current_kb_id:
                cursor.execute('SELECT COUNT(*) as count FROM knowledge_entries WHERE kb_id = ?', 
                             (self.current_kb_id,))
                current_kb_entry_count = cursor.fetchone()["count"]
            
            return {
                "knowledge_bases": kb_count,
                "total_entries": entry_count,
                "current_kb_entries": current_kb_entry_count,
                "current_kb_id": self.current_kb_id,
                "database_path": self.db_path
            }
        except Exception as e:
            logger.error(f"获取统计信息失败: {e}")
            return {}
    
    def close(self):
        """关闭数据库连接"""
        if hasattr(self._local, 'connection'):
            self._local.connection.close()
            logger.info("数据库连接已关闭")