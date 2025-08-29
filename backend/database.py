import sqlite3
import uuid
from pathlib import Path

# Define the path for our database and upload directory
DB_PATH = Path("gpx_store.db")
UPLOAD_DIR = Path("gpx_uploads")

def init_db():
    """
    Initializes the database and creates the 'tracks' table if it doesn't exist.
    Also ensures the upload directory exists.
    """
    # Create the directory for storing GPX files
    UPLOAD_DIR.mkdir(exist_ok=True)

    # Connect to the SQLite database (it will be created if it doesn't exist)
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # Create the 'tracks' table
    # We use TEXT for the id (UUID) and TIMESTAMP for the upload date.
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS tracks (
        id TEXT PRIMARY KEY,
        original_filename TEXT NOT NULL,
        upload_timestamp TEXT NOT NULL
    );
    """)

    # Commit the changes and close the connection
    conn.commit()
    conn.close()
    print("Database initialized successfully.")