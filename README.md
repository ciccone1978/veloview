# 🚴‍♂️ VeloView

A web app to visualize GPX tracks and elevation profiles.

## Tech Stack

- **Backend**: FastAPI (Python)
- **Frontend**: Vue.js + Leaflet + Plotly.js
- **GIS Tools**: `gpxpy`, `geopandas`, `rasterio`

## Setup

### Backend (Conda)

```bash
conda env create -f environment.yml
conda activate veloview
cd backend
uvicorn main:app --reload --port 8000

### Frontend

```bash
cd frontend
npm create vue@latest
npm install
mpm install axios leaflet plotly.js
npm run dev