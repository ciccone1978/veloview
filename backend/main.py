from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import sqlite3
import uuid
from datetime import datetime
from pathlib import Path

from database import DB_PATH, UPLOAD_DIR
from analyzer import analyze_gpx_data 

app = FastAPI()

# --- CORS Configuration ---
# This is the list of "origins" (i.e., websites) that are allowed to make requests to your API.
origins = [
    "http://localhost:5173", # The address of your Vue frontend
    "http://127.0.0.1:5173", # Also add this for consistency
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins, # Allow requests from the origins list
    allow_credentials=True,
    allow_methods=["*"], # Allow all methods (GET, POST, etc.)
    allow_headers=["*"], # Allow all headers
)
# --- End of CORS Configuration ---


@app.get("/")
async def read_root():
    """
    This is the main endpoint that will be called when someone visits the homepage.
    """

    return {"message": "Hello World! Your PathProfiler backend is running."}


# --- NEW: Endpoint to create/upload a new track ---
@app.post("/api/tracks/")
async def create_track(file: UploadFile = File(...)):
    """
    Handles the upload of a new GPX file.
    1. Saves the file to the server's filesystem with a unique ID.
    2. Creates a metadata record in the SQLite database.
    3. Returns the new track's metadata.
    """
    if not file.filename.endswith('.gpx'):
        raise HTTPException(status_code=400, detail="Invalid file type. Please upload a .gpx file.")

    # 1. Generate a unique ID and a safe filepath
    track_id = str(uuid.uuid4())
    filepath = UPLOAD_DIR / f"{track_id}.gpx"

    # 2. Save the uploaded file to the filesystem
    try:
        with open(filepath, "wb") as buffer:
            content = await file.read()
            buffer.write(content)
    except Exception:
        raise HTTPException(status_code=500, detail="Could not save file.")

    # 3. Create a record in the database
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        timestamp = datetime.utcnow().isoformat()

        cursor.execute(
            "INSERT INTO tracks (id, original_filename, upload_timestamp) VALUES (?, ?, ?)",
            (track_id, file.filename, timestamp)
        )
        conn.commit()
        conn.close()
    except Exception:
        # If the DB insert fails, we should ideally delete the saved file.
        # For now, we'll just raise an error.
        raise HTTPException(status_code=500, detail="Could not write to database.")
        
    # 4. Return the metadata of the newly created track
    return {
        "id": track_id,
        "original_filename": file.filename,
        "upload_timestamp": timestamp
    }


# --- Endpoint to get the list of all tracks ---
@app.get("/api/tracks/")
async def get_tracks_list():
    """
    Retrieves a list of all track metadata from the database,
    ordered by the most recently uploaded.
    """
    try:
        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = sqlite3.Row  # This makes rows behave like dictionaries
        cursor = conn.cursor()

        cursor.execute("SELECT id, original_filename, upload_timestamp FROM tracks ORDER BY upload_timestamp DESC")
        tracks = cursor.fetchall()

        conn.close()
        # The list of rows is automatically converted to JSON
        return tracks
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Database error: {e}")


# --- Endpoint to get a single track's full analysis ---
@app.get("/api/tracks/{track_id}")
async def get_track_analysis(track_id: str):
    """
    Retrieves a specific GPX file by its ID, runs the full analysis,
    and returns the GeoJSON result.
    """
    filepath = UPLOAD_DIR / f"{track_id}.gpx"
    
    if not filepath.exists():
        raise HTTPException(status_code=404, detail="Track not found.")

    try:
        with open(filepath, "rb") as f:
            gpx_file_contents = f.read()
        
        # The same analysis function we've already perfected
        analysis_results = analyze_gpx_data(gpx_file_contents)
        return analysis_results

    except ValueError as e:
        raise HTTPException(status_code=422, detail=f"Error processing GPX file: {e}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"An unexpected error occurred: {e}")
