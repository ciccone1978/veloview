from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware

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


# --- GPX File Upload Endpoint ---
@app.post("/api/process-gpx/")
async def process_gpx(file: UploadFile = File(...)):
    """
    Receives a GPX file, processes it using the analyzer, 
    and returns the full analysis results.
    """
    
    if not file.filename.endswith('.gpx'):
        # Use HTTPException to send back a proper error response
        raise HTTPException(status_code=400, detail="Invalid file type. Please upload a .gpx file.")
    
    try:
        # Read the file contents into memory
        gpx_file_contents = await file.read()
        
        # Call the main analysis function
        analysis_results = analyze_gpx_data(gpx_file_contents)
        
        # Return the full dictionary of results
        return analysis_results
    
    except ValueError as e:
        # Handle specific known errors (e.g., bad GPX format)
        raise HTTPException(status_code=422, detail=f"Error processing GPX file: {e}")
    except Exception as e:
        # Handle any other unexpected errors
        raise HTTPException(status_code=500, detail=f"An unexpected error occurred: {e}")