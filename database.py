import sqlite3
from datetime import datetime

DB_NAME = "sentinelpk.db"

def init_db():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS saved_reports (
            video_id TEXT PRIMARY KEY,
            platform TEXT,
            content_type TEXT,
            title TEXT,
            saved_at TEXT
        )
    """)
    conn.commit()
    conn.close()

def save_report_db(video_id, platform, content_type, title):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    saved_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    c.execute("""
        INSERT OR REPLACE INTO saved_reports (video_id, platform, content_type, title, saved_at)
        VALUES (?, ?, ?, ?, ?)
    """, (str(video_id), str(platform), str(content_type), str(title), saved_at))
    conn.commit()
    conn.close()

def get_saved_reports_db():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("SELECT video_id, platform, content_type, title, saved_at FROM saved_reports ORDER BY saved_at DESC")
    rows = c.fetchall()
    conn.close()
    return rows