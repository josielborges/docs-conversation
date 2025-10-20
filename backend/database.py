import sqlite3
from datetime import datetime
from typing import List, Dict, Optional
import json

class Database:
    def __init__(self, db_path: str = "notebooks.db"):
        self.db_path = db_path
        self.init_db()
    
    def get_connection(self):
        return sqlite3.connect(self.db_path)
    
    def init_db(self):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS notebooks (
                id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                summary TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS sources (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                notebook_id TEXT NOT NULL,
                name TEXT NOT NULL,
                type TEXT NOT NULL,
                view_url TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (notebook_id) REFERENCES notebooks(id) ON DELETE CASCADE
            )
        """)
        
        # Add view_url column if it doesn't exist
        cursor.execute("PRAGMA table_info(sources)")
        columns = [column[1] for column in cursor.fetchall()]
        if 'view_url' not in columns:
            cursor.execute("ALTER TABLE sources ADD COLUMN view_url TEXT")
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS conversations (
                id TEXT PRIMARY KEY,
                notebook_id TEXT NOT NULL,
                title TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (notebook_id) REFERENCES notebooks(id) ON DELETE CASCADE
            )
        """)
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS chat_messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                conversation_id TEXT NOT NULL,
                role TEXT NOT NULL,
                content TEXT NOT NULL,
                sources TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (conversation_id) REFERENCES conversations(id) ON DELETE CASCADE
            )
        """)
        
        conn.commit()
        conn.close()
    
    def create_notebook(self, notebook_id: str, name: str):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("INSERT INTO notebooks (id, name) VALUES (?, ?)", (notebook_id, name))
        conn.commit()
        conn.close()
    
    def get_all_notebooks(self) -> List[Dict]:
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id, name, summary, created_at FROM notebooks ORDER BY created_at DESC")
        notebooks = [{"id": row[0], "name": row[1], "summary": row[2], "created_at": row[3]} for row in cursor.fetchall()]
        conn.close()
        return notebooks
    
    def get_notebook_summary(self, notebook_id: str) -> Optional[str]:
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT summary FROM notebooks WHERE id = ?", (notebook_id,))
        result = cursor.fetchone()
        conn.close()
        return result[0] if result else None
    
    def update_notebook_summary(self, notebook_id: str, summary: str):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("UPDATE notebooks SET summary = ? WHERE id = ?", (summary, notebook_id))
        conn.commit()
        conn.close()
    
    def rename_notebook(self, notebook_id: str, name: str):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("UPDATE notebooks SET name = ? WHERE id = ?", (name, notebook_id))
        conn.commit()
        conn.close()
    
    def delete_notebook(self, notebook_id: str):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM notebooks WHERE id = ?", (notebook_id,))
        conn.commit()
        conn.close()
    
    def add_source(self, notebook_id: str, name: str, source_type: str, view_url: str = None):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("INSERT INTO sources (notebook_id, name, type, view_url) VALUES (?, ?, ?, ?)", 
                      (notebook_id, name, source_type, view_url))
        conn.commit()
        conn.close()
    
    def get_sources(self, notebook_id: str) -> List[Dict]:
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id, name, type, view_url, created_at FROM sources WHERE notebook_id = ? ORDER BY created_at DESC", 
                      (notebook_id,))
        sources = [{"id": row[0], "name": row[1], "type": row[2], "view_url": row[3], "created_at": row[4]} for row in cursor.fetchall()]
        conn.close()
        return sources
    
    def create_conversation(self, conversation_id: str, notebook_id: str, title: str):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("INSERT INTO conversations (id, notebook_id, title) VALUES (?, ?, ?)", 
                      (conversation_id, notebook_id, title))
        conn.commit()
        conn.close()
    
    def get_conversations(self, notebook_id: str) -> List[Dict]:
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id, title, created_at FROM conversations WHERE notebook_id = ? ORDER BY created_at DESC", 
                      (notebook_id,))
        conversations = [{
            "id": row[0],
            "title": row[1],
            "created_at": row[2]
        } for row in cursor.fetchall()]
        conn.close()
        return conversations
    
    def delete_conversation(self, conversation_id: str):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM conversations WHERE id = ?", (conversation_id,))
        conn.commit()
        conn.close()
    
    def add_chat_message(self, conversation_id: str, role: str, content: str, sources: Optional[List[str]] = None):
        conn = self.get_connection()
        cursor = conn.cursor()
        sources_json = json.dumps(sources) if sources else None
        cursor.execute("INSERT INTO chat_messages (conversation_id, role, content, sources) VALUES (?, ?, ?, ?)", 
                      (conversation_id, role, content, sources_json))
        conn.commit()
        conn.close()
    
    def get_chat_history(self, conversation_id: str) -> List[Dict]:
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT role, content, sources, created_at FROM chat_messages WHERE conversation_id = ? ORDER BY created_at ASC", 
                      (conversation_id,))
        messages = [{
            "role": row[0],
            "content": row[1],
            "sources": json.loads(row[2]) if row[2] else [],
            "created_at": row[3]
        } for row in cursor.fetchall()]
        conn.close()
        return messages
