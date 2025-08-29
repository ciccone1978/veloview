import gpxpy
import pandas as pd
import geopandas as gpd
import numpy as np
import json
from shapely.geometry import LineString, Point
from scipy.signal import savgol_filter
from datetime import timedelta # <-- Import timedelta for time calculations

# --- HELPER FUNCTIONS (No changes here) ---
def smooth_elevation(elevations: np.ndarray, window_length: int) -> np.ndarray:
    # ... (same as before)
    num_points = len(elevations)
    if num_points < 5 or window_length < 5: return elevations
    if window_length > num_points: window_length = num_points
    if window_length % 2 == 0: window_length -= 1
    return savgol_filter(elevations, window_length, 2)

def calculate_ascent_descent(elevations: np.ndarray, min_step: float) -> tuple[float, float]:
    # ... (same as before)
    elevation_diffs = np.diff(elevations)
    ascent = np.sum(elevation_diffs[elevation_diffs > min_step])
    descent = np.sum(elevation_diffs[elevation_diffs < -min_step])
    return ascent, abs(descent)

# --- MAIN ANALYSIS FUNCTION (UPDATED) ---
def analyze_gpx_data(gpx_file_contents: bytes):
    try:
        gpx = gpxpy.parse(gpx_file_contents)
        
        if not gpx.tracks or not gpx.tracks[0].segments:
            raise ValueError("GPX file contains no tracks or segments.")

        points = gpx.tracks[0].segments[0].points
        
        # --- Data Validation ---
        if not all(p.elevation is not None for p in points):
            raise ValueError("GPX file is missing elevation data.")
        has_time = all(p.time is not None for p in points)

        # --- Data Extraction & Processing ---
        coords_lon_lat = [(p.longitude, p.latitude) for p in points]
        elevations_raw = np.array([p.elevation for p in points])
        
        gdf_points = gpd.GeoDataFrame(geometry=[Point(lon, lat) for lon, lat in coords_lon_lat], crs="EPSG:4697")
        
        gdf_projected = gdf_points.to_crs(gdf_points.estimate_utm_crs())
        distances = np.zeros(len(gdf_projected))
        distances[1:] = np.sqrt((gdf_projected.geometry.x.diff() ** 2) + (gdf_projected.geometry.y.diff() ** 2)).iloc[1:].cumsum()

        elevations_for_ascent = smooth_elevation(elevations_raw, window_length=5)
        total_ascent, total_descent = calculate_ascent_descent(elevations_for_ascent, min_step=0.1)
        elevations_for_plot = smooth_elevation(elevations_raw, window_length=51)
        
        # --- NEW: Time and Speed Calculation ---
        total_time_str = "N/A"
        avg_speed_kph = 0.0
        if has_time:
            start_time = points[0].time
            end_time = points[-1].time
            total_duration_seconds = (end_time - start_time).total_seconds()

            # Format time into HH:MM:SS or MM:SS
            td = timedelta(seconds=total_duration_seconds)
            hours, remainder = divmod(td.seconds, 3600)
            minutes, seconds = divmod(remainder, 60)
            if hours > 0:
                total_time_str = f"{hours:02}:{minutes:02}:{seconds:02}"
            else:
                total_time_str = f"{minutes:02}:{seconds:02}"

            # Calculate average speed if there is time and distance
            if total_duration_seconds > 0:
                avg_speed_mps = distances[-1] / total_duration_seconds
                avg_speed_kph = round(avg_speed_mps * 3.6, 1)

        # --- Build GeoDataFrame for Export ---
        track_geometry = LineString(coords_lon_lat)
        properties = {
            "statistics": {
                "total_distance_km": round(distances[-1] / 1000, 2),
                "total_ascent_m": round(total_ascent),
                "total_descent_m": round(total_descent),
                "max_elevation_m": round(np.max(elevations_raw)),
                "total_time_str": total_time_str,      # <-- Add new stat
                "avg_speed_kph": avg_speed_kph        # <-- Add new stat
            },
            "elevation_profile": [
                {"distance": d, "elevation": e} 
                for d, e in zip(distances, elevations_for_plot)
            ]
        }
        track_gdf = gpd.GeoDataFrame([{}], geometry=[track_geometry], crs="EPSG:4326")
        
        geojson_dict = json.loads(track_gdf.to_json())
        geojson_dict['features'][0]['properties'] = properties
        
        return geojson_dict

    except Exception as e:
        raise e