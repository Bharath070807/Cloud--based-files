"""
database.py
SQLite database layer: schema creation + CRUD helpers for
Users, Files, and Activity Logs tables (see project spec, section 13).
"""

import sqlite3
import datetime
from config import DB_PATH


def get_connection():
    """Return a new SQLite connection with row access by column name."""
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    """Create all required tables if they do not already exist."""
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            UserID INTEGER PRIMARY KEY AUTOINCREMENT,
            Name TEXT NOT NULL,
            Email TEXT NOT NULL UNIQUE,
            Password TEXT NOT NULL,
            Salt TEXT NOT NULL,
            CreatedAt TEXT NOT NULL
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS files (
            FileID INTEGER PRIMARY KEY AUTOINCREMENT,
            UserID INTEGER NOT NULL,
            FileName TEXT NOT NULL,
            FileType TEXT,
            FileSize REAL,
            Folder TEXT DEFAULT 'root',
            StoragePath TEXT NOT NULL,
            UploadDate TEXT NOT NULL,
            ShareLink TEXT,
            FOREIGN KEY (UserID) REFERENCES users (UserID) ON DELETE CASCADE
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS activity_log (
            LogID INTEGER PRIMARY KEY AUTOINCREMENT,
            UserID INTEGER NOT NULL,
            Action TEXT NOT NULL,
            Details TEXT,
            Timestamp TEXT NOT NULL,
            FOREIGN KEY (UserID) REFERENCES users (UserID) ON DELETE CASCADE
        )
    """)

    conn.commit()
    conn.close()


# ---------------------------------------------------------------------------
# Users
# ---------------------------------------------------------------------------
def create_user(name, email, password_hash, salt):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO users (Name, Email, Password, Salt, CreatedAt) VALUES (?, ?, ?, ?, ?)",
        (name, email, password_hash, salt, datetime.datetime.now().isoformat()),
    )
    conn.commit()
    user_id = cur.lastrowid
    conn.close()
    return user_id


def get_user_by_email(email):
    conn = get_connection()
    row = conn.execute("SELECT * FROM users WHERE Email = ?", (email,)).fetchone()
    conn.close()
    return row


def get_user_by_id(user_id):
    conn = get_connection()
    row = conn.execute("SELECT * FROM users WHERE UserID = ?", (user_id,)).fetchone()
    conn.close()
    return row


# ---------------------------------------------------------------------------
# Files
# ---------------------------------------------------------------------------
def add_file(user_id, filename, filetype, filesize, folder, storage_path, share_link=None):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """INSERT INTO files
           (UserID, FileName, FileType, FileSize, Folder, StoragePath, UploadDate, ShareLink)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
        (user_id, filename, filetype, filesize, folder, storage_path,
         datetime.datetime.now().isoformat(), share_link),
    )
    conn.commit()
    file_id = cur.lastrowid
    conn.close()
    return file_id


def get_files_for_user(user_id, folder=None, search_term=None):
    conn = get_connection()
    query = "SELECT * FROM files WHERE UserID = ?"
    params = [user_id]

    if folder:
        query += " AND Folder = ?"
        params.append(folder)

    if search_term:
        query += " AND FileName LIKE ?"
        params.append(f"%{search_term}%")

    query += " ORDER BY UploadDate DESC"
    rows = conn.execute(query, params).fetchall()
    conn.close()
    return rows


def get_file_by_id(file_id):
    conn = get_connection()
    row = conn.execute("SELECT * FROM files WHERE FileID = ?", (file_id,)).fetchone()
    conn.close()
    return row


def get_file_by_share_link(share_link):
    conn = get_connection()
    row = conn.execute("SELECT * FROM files WHERE ShareLink = ?", (share_link,)).fetchone()
    conn.close()
    return row


def delete_file(file_id):
    conn = get_connection()
    conn.execute("DELETE FROM files WHERE FileID = ?", (file_id,))
    conn.commit()
    conn.close()


def set_share_link(file_id, share_link):
    conn = get_connection()
    conn.execute("UPDATE files SET ShareLink = ? WHERE FileID = ?", (share_link, file_id))
    conn.commit()
    conn.close()


def get_distinct_folders(user_id):
    conn = get_connection()
    rows = conn.execute(
        "SELECT DISTINCT Folder FROM files WHERE UserID = ? ORDER BY Folder", (user_id,)
    ).fetchall()
    conn.close()
    folders = [r["Folder"] for r in rows]
    if "root" not in folders:
        folders.insert(0, "root")
    return folders


def get_total_storage_used(user_id):
    conn = get_connection()
    row = conn.execute(
        "SELECT COALESCE(SUM(FileSize), 0) AS total FROM files WHERE UserID = ?", (user_id,)
    ).fetchone()
    conn.close()
    return row["total"]


# ---------------------------------------------------------------------------
# Activity log
# ---------------------------------------------------------------------------
def log_activity(user_id, action, details=""):
    conn = get_connection()
    conn.execute(
        "INSERT INTO activity_log (UserID, Action, Details, Timestamp) VALUES (?, ?, ?, ?)",
        (user_id, action, details, datetime.datetime.now().isoformat()),
    )
    conn.commit()
    conn.close()


def get_activity_for_user(user_id, limit=50):
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM activity_log WHERE UserID = ? ORDER BY Timestamp DESC LIMIT ?",
        (user_id, limit),
    ).fetchall()
    conn.close()
    return rows
