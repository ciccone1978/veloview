<template>
  <div class="map-view-container">
    
    <div class="controls">
      <h2>Upload GPX File</h2>
      <p>Select a GPX file from your computer to see the track on the map.</p>
      
      <div class="file-input-wrapper">
        <label for="gpx-file">GPX File:</label>
        <input 
          type="file" 
          id="gpx-file"
          accept=".gpx" 
          @change="handleFileUpload"
          :disabled="isLoading" 
        />
      </div>

      <div v-if="isLoading" class="status-message loading">
        Processing file, please wait...
      </div>
      <!-- We can hide the raw response now, or keep it for debugging -->
      <div v-if="uploadResponse && uploadResponse.error" class="status-message error">
         <p><strong>Error:</strong> {{ uploadResponse.message }}</p>
      </div>
    </div>

    <div ref="mapContainer" class="map-container"></div>
  </div>
</template>

<script setup>
import { onMounted, ref } from 'vue';
import L from 'leaflet';
import 'leaflet/dist/leaflet.css';
import axios from 'axios';

// --- State Management Refs ---
const mapContainer = ref(null);
const isLoading = ref(false);
const uploadResponse = ref(null); // Will store the full response for debugging

// NEW: Refs to store the map instance and the track layer
const map = ref(null);
const trackLayer = ref(null);

const API_URL = 'http://127.0.0.1:8000/api/process-gpx/';

const handleFileUpload = async (event) => {
  const file = event.target.files[0];
  if (!file) return;

  isLoading.value = true;
  uploadResponse.value = null;

  // NEW: If a track already exists on the map, remove it before uploading a new one
  if (trackLayer.value) {
    trackLayer.value.remove();
  }

  const formData = new FormData();
  formData.append('file', file);

  try {
    const response = await axios.post(API_URL, formData);
    uploadResponse.value = response.data; // Store for debugging
    
    // --- NEW: Call the function to draw the track ---
    drawTrack(response.data.track_points);

  } catch (error) {
    uploadResponse.value = {
      error: true,
      message: error.response?.data?.detail || error.message
    };
    console.error("Error uploading file:", error);
  } finally {
    isLoading.value = false;
    // Reset the file input so the user can upload the same file again
    event.target.value = '';
  }
};

// --- NEW: Function to draw the track on the map ---
const drawTrack = (trackPoints) => {
  if (!map.value || !trackPoints || trackPoints.length === 0) {
    console.error("Map is not initialized or track points are empty.");
    return;
  }
  
  // 1. Create a polyline from the coordinates
  const polyline = L.polyline(trackPoints, { 
    color: 'red',
    weight: 3 
  });

  // 2. Add the polyline to the map
  trackLayer.value = polyline.addTo(map.value);

  // 3. Fit the map's view to the bounds of the track
  map.value.fitBounds(polyline.getBounds(), {
    padding: [50, 50] // Add some padding around the track
  });
};


// --- UPDATED: onMounted hook ---
onMounted(() => {
  if (mapContainer.value) {
    // Store the map instance in our ref
    map.value = L.map(mapContainer.value).setView([51.505, -0.09], 13);
    
    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
      attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
    }).addTo(map.value);
  }
});
</script>

<style scoped>
/* ... (previous styles remain the same) ... */
.map-view-container {
  display: flex;
  flex-direction: column;
  height: 90vh;
  padding: 20px;
  box-sizing: border-box;
}
.controls {
  padding: 15px;
  border: 1px solid #ccc;
  border-radius: 8px;
  background-color: #f9f9f9;
  margin-bottom: 20px;
  box-shadow: 0 2px 4px rgba(0,0,0,0.1);
}
.controls h2 { margin-top: 0; }
.file-input-wrapper { margin-top: 15px; }
label { margin-right: 10px; font-weight: bold; }
input[type="file"] { font-family: inherit; font-size: 1rem; }
.map-container {
  flex-grow: 1;
  border-radius: 8px;
  border: 1px solid #ccc;
}
.status-message {
  margin-top: 15px;
  padding: 10px;
  border-radius: 5px;
}
.loading {
  color: #004085;
  background-color: #cce5ff;
  border: 1px solid #b8daff;
}
/* NEW: Error message style */
.error {
  color: #721c24;
  background-color: #f8d7da;
  border: 1px solid #f5c6cb;
}
</style>