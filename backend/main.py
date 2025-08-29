from fastapi import FastAPI, File, UploadFile
from fastapi.middleware.cors import CORSMiddleware # Import the middleware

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


# --- GPX File Upload Endpoint ---
# We use @app.post() because the frontend will be SENDING data.
# The URL is "/api/process-gpx/"
@app.post("/api/process-gpx/")
async def process_gpx(file: UploadFile = File(...)):
    """
    Receives a GPX file from the frontend.

    For now, it just confirms receipt and returns the filename.

    - 'file: UploadFile': This tells FastAPI to expect a file upload.
    - '= File(...)': This makes the file a required parameter.
    """
    
    # In this step, we just return a success message.
    # The filename is available in 'file.filename'.
    return {
        "message": "File received successfully!",
        "filename": file.filename,
        "content_type": file.content_type,
    }