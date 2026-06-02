import sqlite3
import json
from datetime import datetime
from pathlib import Path

DB_PATH = Path(__file__).parent.parent / "warehouse.db"


def get_connection():
    return sqlite3.connect(DB_PATH)


def init_db():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS upload_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            filename TEXT NOT NULL,
            upload_time TEXT NOT NULL,
            rows INTEGER,
            columns INTEGER,
            file_size_kb REAL,
            missing_count INTEGER,
            duplicate_count INTEGER
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS preprocessing_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            upload_id INTEGER,
            operation TEXT NOT NULL,
            details TEXT,
            applied_at TEXT NOT NULL,
            FOREIGN KEY (upload_id) REFERENCES upload_history(id)
        )
    """)

    conn.commit()
    conn.close()


def save_upload(filename, rows, columns, file_size_kb, missing_count, duplicate_count):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO upload_history (filename, upload_time, rows, columns, file_size_kb, missing_count, duplicate_count)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (filename, datetime.now().strftime("%Y-%m-%d %H:%M:%S"), rows, columns,
          round(file_size_kb, 2), missing_count, duplicate_count))
    upload_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return upload_id


def save_log(upload_id, operation, details: dict):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO preprocessing_logs (upload_id, operation, details, applied_at)
        VALUES (?, ?, ?, ?)
    """, (upload_id, operation, json.dumps(details, ensure_ascii=False),
          datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
    conn.commit()
    conn.close()


def get_history():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM upload_history ORDER BY upload_time DESC LIMIT 50")
    rows = cursor.fetchall()
    conn.close()
    return rows


def get_logs(upload_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT operation, details, applied_at FROM preprocessing_logs WHERE upload_id = ? ORDER BY id",
        (upload_id,)
    )
    rows = cursor.fetchall()
    conn.close()
    return rows


def clear_history():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM preprocessing_logs")
    cursor.execute("DELETE FROM upload_history")
    conn.commit()
    conn.close()
