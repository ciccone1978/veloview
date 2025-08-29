import gpxpy
import pandas as pd
import geopandas as gpd
import numpy as np
import json
from shapely.geometry import LineString, Point
from scipy.signal import savgol_filter

# --- HELPER FUNCTIONS (No changes here) ---
def smooth_elevation(elevations: np.ndarray, window_length: int) -> np.ndarray:
    # ... (same as before)
    num_points = len(elevations)
    if num_points < 5 or window_length < 5:
        return elevations
    if window_length > num_points:
        window_length = num_points
    if window_length % 2 == 0:
        window_length -= 1
    return savgol_filter(elevations, window_length, 2)

def calculate_ascent_descent(elevations: np.ndarray, min_step: float) -> tuple[float, float]:
    # ... (same as before)
    elevation_diffs = np.diff(elevations)
    ascent = np.sum(elevation_diffs[elevation_diffs > min_step])
    descent = np.sum(elevation_diffs[elevation_diffs < -min_step])
    return ascent, abs(descent)

# --- MAIN ANALYSIS FUNCTION ---
def analyze_gpx_data(gpx_file_contents: bytes):
    try:
        gpx = gpxpy.parse(gpx_file_contents)
        
        if not gpx.tracks or not gpx.tracks[0].segments:
            raise ValueError("GPX file contains no tracks or segments.")

        points = gpx.tracks[0].segments[0].points
        
        if not all(p.elevation is not None for p in points):
            raise ValueError("GPX file is missing elevation data for profiling.")

        # --- Data Extraction & Processing ---
        coords_lon_lat = [(p.longitude, p.latitude) for p in points]
        elevations_raw = np.array([p.elevation for p in points])
        
        gdf_points = gpd.GeoDataFrame(geometry=[Point(lon, lat) for lon, lat in coords_lon_lat], crs="EPSG:4326")
        
        gdf_projected = gdf_points.to_crs(gdf_points.estimate_utm_crs())
        distances = np.zeros(len(gdf_projected))
        distances[1:] = np.sqrt(
            (gdf_projected.geometry.x.diff() ** 2) + 
            (gdf_projected.geometry.y.diff() ** 2)
        ).iloc[1:].cumsum()

        elevations_for_ascent = smooth_elevation(elevations_raw, window_length=5)
        total_ascent, total_descent = calculate_ascent_descent(elevations_for_ascent, min_step=0.1)
        elevations_for_plot = smooth_elevation(elevations_raw, window_length=51)

        # --- Build the GeoDataFrame for Export ---
        
        # 1. Create the geometry for our single feature: a LineString of all points.
        track_geometry = LineString(coords_lon_lat)

        # 2. Create the properties data. These will become the columns of the GeoDataFrame.
        properties = {
            "statistics": {
                "total_distance_km": round(distances[-1] / 1000, 2),
                "total_ascent_m": round(total_ascent),
                "total_descent_m": round(total_descent),
                "min_elevation_m": round(np.min(elevations_raw)),
                "max_elevation_m": round(np.max(elevations_raw)),
            },
            "elevation_profile": [
                {"distance": round(d, 2), "elevation": round(e, 2)} 
                for d, e in zip(distances, elevations_for_plot)
            ]
        }
        
        # 3. Create the GeoDataFrame with one row.
        #    The geometry goes in a special 'geometry' column.
        #    All other properties become their own columns.
        track_gdf = gpd.GeoDataFrame(
            [properties], # The data for the rows
            geometry=[track_geometry], # The geometry for each row
            crs="EPSG:4326"
        )
        
        # 4. Convert the GeoDataFrame to a GeoJSON string.
        geojson_string = track_gdf.to_json()
        
        # 5. FastAPI needs a dictionary/list to auto-convert to JSON, so we parse the string back.
        return json.loads(geojson_string)

    except Exception as e:
        raise e