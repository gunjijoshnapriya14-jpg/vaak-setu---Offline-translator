"""
Vaak Setu - SQLite Translation History Database Manager
Department: CSE - Data Science | College Mini Project

This module provides persistent storage for all user translations.
It uses Python's built-in SQLite3 library without requiring any external database servers.
"""

import os
import sqlite3
from datetime import datetime
from typing import List, Dict, Any, Optional


class HistoryDatabase:
    """
    Manages SQLite database operations for Vaak Setu translation logs.
    """

    def __init__(self, db_path: Optional[str] = None):
        if db_path is None:
            base_dir = os.path.dirname(os.path.abspath(__file__))
            db_path = os.path.join(base_dir, "vaak_setu_history.db")
        self.db_path = db_path
        self.init_db()

    def get_connection(self) -> sqlite3.Connection:
        """Create and return a database connection with UTF-8 text factory."""
        conn = sqlite3.connect(self.db_path)
        conn.text_factory = str
        return conn

    def init_db(self) -> None:
        """Initialize database tables if they do not exist."""
        conn = self.get_connection()
        try:
            with conn:
                cursor = conn.cursor()
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS translation_history (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        timestamp TEXT NOT NULL,
                        source_lang TEXT NOT NULL,
                        target_lang TEXT NOT NULL,
                        source_text TEXT NOT NULL,
                        translated_text TEXT NOT NULL,
                        method TEXT DEFAULT 'offline'
                    )
                """)
        finally:
            conn.close()

    def add_history(
        self,
        source_lang: str,
        target_lang: str,
        source_text: str,
        translated_text: str,
        method: str = "offline"
    ) -> int:
        """
        Record a translation in the history table.
        Returns the inserted record's row ID.
        """
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        conn = self.get_connection()
        try:
            with conn:
                cursor = conn.cursor()
                cursor.execute("""
                    INSERT INTO translation_history 
                    (timestamp, source_lang, target_lang, source_text, translated_text, method)
                    VALUES (?, ?, ?, ?, ?, ?)
                """, (now, source_lang, target_lang, source_text.strip(), translated_text.strip(), method))
                return cursor.lastrowid or 0
        finally:
            conn.close()

    def get_history(self, limit: int = 100) -> List[Dict[str, Any]]:
        """
        Retrieve recent translation history records ordered newest first.
        """
        conn = self.get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT id, timestamp, source_lang, target_lang, source_text, translated_text, method
                FROM translation_history
                ORDER BY id DESC
                LIMIT ?
            """, (limit,))
            rows = cursor.fetchall()

            history = []
            for row in rows:
                history.append({
                    "id": row[0],
                    "timestamp": row[1],
                    "source_lang": row[2],
                    "target_lang": row[3],
                    "source_text": row[4],
                    "translated_text": row[5],
                    "method": row[6]
                })
            return history
        finally:
            conn.close()

    def search_history(self, keyword: str, limit: int = 50) -> List[Dict[str, Any]]:
        """
        Search history entries matching keyword in source or translated text.
        """
        term = f"%{keyword.strip()}%"
        conn = self.get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT id, timestamp, source_lang, target_lang, source_text, translated_text, method
                FROM translation_history
                WHERE source_text LIKE ? OR translated_text LIKE ?
                ORDER BY id DESC
                LIMIT ?
            """, (term, term, limit))
            rows = cursor.fetchall()

            results = []
            for row in rows:
                results.append({
                    "id": row[0],
                    "timestamp": row[1],
                    "source_lang": row[2],
                    "target_lang": row[3],
                    "source_text": row[4],
                    "translated_text": row[5],
                    "method": row[6]
                })
            return results
        finally:
            conn.close()

    def clear_history(self) -> None:
        """Delete all history records from the database."""
        conn = self.get_connection()
        try:
            with conn:
                cursor = conn.cursor()
                cursor.execute("DELETE FROM translation_history")
        finally:
            conn.close()

    def delete_record(self, record_id: int) -> bool:
        """Delete a single history record by ID."""
        conn = self.get_connection()
        try:
            with conn:
                cursor = conn.cursor()
                cursor.execute("DELETE FROM translation_history WHERE id = ?", (record_id,))
                return cursor.rowcount > 0
        finally:
            conn.close()