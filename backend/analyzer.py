import gpxpy
from typing import List, Tuple

# --- MAIN ANALYSIS FUNCTION (Simplified) ---

def analyze_gpx_data(gpx_file_contents: bytes) -> dict:
    """
    Parses GPX data from memory and extracts only the track coordinates.
    
    Returns a dictionary containing the track points.
    """
    try:
        gpx = gpxpy.parse(gpx_file_contents)
        
        if not gpx.tracks or not gpx.tracks[0].segments:
            raise ValueError("GPX file contains no tracks or segments.")

        segment = gpx.tracks[0].segments[0]
        
        # Extract coordinates as a list of [latitude, longitude] pairs.
        # Leaflet expects this format [lat, lon].
        coords: List[Tuple[float, float]] = [
            (p.latitude, p.longitude) for p in segment.points
        ]

        if not coords:
            raise ValueError("No points found in the GPX track.")

        # --- Structure the Minimal Results ---
        results = {
            "track_points": coords
        }
        return results

    except gpxpy.gpx.GPXException as e:
        # Handle specific GPX parsing errors
        raise ValueError(f"Failed to parse GPX file: {e}")
    except Exception as e:
        # Propagate other errors
        raise e