import sys
import sqlite3
from pathlib import Path
from datetime import datetime
from config import DB_PATH, BASE_DIR

class TaoCuocHopMoiService:
    @staticmethod
    def tao_cuoc_hop(meeting_id, title, start_time, end_time, location, host_id, description, status):
        conn = sqlite3.connect(str(DB_PATH))
        try:
            conn.execute("""
                INSERT INTO meetings (meeting_id, title, start_time, end_time, location, host_id, description, status, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, datetime('now','localtime'))
            """, (meeting_id, title, start_time, end_time, location, host_id, description, status))
            conn.commit()
        finally:
            conn.close()

    @staticmethod
    def them_nguoi_tham_gia(meeting_id, person_ids, role='attendee'):
        conn = sqlite3.connect(str(DB_PATH))
        try:
            for pid in person_ids:
                conn.execute("""
                    INSERT OR IGNORE INTO meeting_attendees (meeting_id, person_id, role)
                    VALUES (?, ?, ?)
                """, (meeting_id, pid, role))
            conn.commit()
        finally:
            conn.close()

    @staticmethod
    def them_nguoi_tham_gia(meeting_id, person_ids, role='attendee'):
        conn = sqlite3.connect(str(DB_PATH))
        try:
            for pid in person_ids:
                conn.execute("""
                    INSERT OR IGNORE INTO meeting_attendees (meeting_id, person_id, role)
                    VALUES (?, ?, ?)
                """, (meeting_id, pid, role))
            conn.commit()
        finally:
            conn.close()

    @staticmethod
    def lay_cuoc_hop(meeting_id):
        conn = sqlite3.connect(str(DB_PATH))
        conn.row_factory = sqlite3.Row
        try:
            row = conn.execute("SELECT * FROM meetings WHERE meeting_id = ?", (meeting_id,)).fetchone()
            return dict(row) if row else None
        finally:
            conn.close()