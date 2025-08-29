<template>
  <div class="map-view-container">
    <div class="controls">
      <h2>Upload GPX File</h2>
      <p v-if="!isMapInitialized">Map is loading, please wait...</p>
      <p v-else>Select a GPX file to begin the analysis.</p>
      
      <div class="file-input-wrapper">
        <label for="gpx-file">GPX File:</label>
        <input 
          type="file" 
          id="gpx-file"
          accept=".gpx" 
          @change="handleFileUpload"
          :disabled="isLoading || !isMapInitialized"
        />
      </div>
      <div v-if="isLoading" class="status-message loading">
        Processing file, please wait...
      </div>
      <div v-if="uploadError" class="status-message error">
         <p><strong>Error:</strong> {{ uploadError }}</p>
      </div>
    </div>

    <!-- Add the StatsPanel component -->
    <StatsPanel 
      v-if="statisticsData"
      :stats-data="statisticsData"
    />

    <div class="content-wrapper">
      <div ref="mapContainer" class="map-container"></div>
      <ElevationChart 
        v-if="elevationData.length > 0"
        :profile-data="elevationData" 
        class="elevation-chart"
      />
    </div>

    <!-- Optional: Uncomment this to see the raw backend response for debugging -->
    <!--
    <div v-if="rawResponse" class="debug-panel">
      <h3>Raw Backend Response</h3>
      <pre>{{ rawResponse }}</pre>
    </div>
    -->

  </div>
</template>

<script setup>
import { onMounted, ref } from 'vue';
import L from 'leaflet';
import 'leaflet/dist/leaflet.css';
import axios from 'axios';
import ElevationChart from '@/components/ElevationChart.vue';
import StatsPanel from '@/components/StatsPanel.vue';


// --- State Management Refs ---
const mapContainer = ref(null);
const isLoading = ref(false);
const uploadError = ref(null);
const isMapInitialized = ref(false);
const map = ref(null);
const trackFeatureGroup = ref(null);
const elevationData = ref([]);
const rawResponse = ref(null); // To store raw data for debugging
const statisticsData = ref(null);

const API_URL = 'http://127.0.0.1:8000/api/process-gpx/';

const startIcon = L.icon({ iconUrl: '/marker-start.png', iconSize: [32, 32], iconAnchor: [16, 32], popupAnchor: [0, -32] });
const endIcon = L.icon({ iconUrl: '/marker-end.png', iconSize: [32, 32], iconAnchor: [16, 32], popupAnchor: [0, -32] });

const handleFileUpload = async (event) => {
  const file = event.target.files[0];
  if (!file) return;

  // --- Reset state before upload ---
  isLoading.value = true;
  uploadError.value = null;
  elevationData.value = [];
  rawResponse.value = null;
  statisticsData.value = null;

  if (trackFeatureGroup.value) {
    trackFeatureGroup.value.remove();
  }

  const formData = new FormData();
  formData.append('file', file);

  try {
    const response = await axios.post(API_URL, formData);
    const geojsonData = response.data;
    rawResponse.value = geojsonData; // Store for debugging

    // --- Correctly parse the GeoJSON response ---
    if (!geojsonData || !geojsonData.features || geojsonData.features.length === 0) {
      throw new Error("Invalid GeoJSON response from server.");
    }
    
    const trackFeature = geojsonData.features[0];
    const properties = trackFeature.properties;
    
    drawTrack(geojsonData);
    
    statisticsData.value = properties.statistics || null;
    elevationData.value = properties.elevation_profile || [];

  } catch (error) {
    uploadError.value = error.response?.data?.detail || error.message || "An unknown error occurred.";
    console.error("Error during file processing:", error);
  } finally {
    isLoading.value = false;
    event.target.value = ''; // Allows uploading the same file again
  }
};

const drawTrack = (geojsonData) => {
  if (!isMapInitialized.value || !map.value) return;
  
  // 1. Use Leaflet's native L.geoJSON layer. It's the best way to handle GeoJSON.
  const geoJsonLayer = L.geoJSON(geojsonData, {
    style: {
      color: '#e32214',
      weight: 3,
    }
  });

  // 2. Extract start and end points from the geometry for the markers.
  const coordinates = geojsonData.features[0].geometry.coordinates;
  if (!coordinates || coordinates.length === 0) return;

  // IMPORTANT: Leaflet markers expect [lat, lon], but GeoJSON is [lon, lat].
  // We must reverse the coordinate pairs for the markers.
  const startPoint = [...coordinates[0]].reverse();
  const endPoint = [...coordinates[coordinates.length - 1]].reverse();

  // 3. Create markers.
  const startMarker = L.marker(startPoint, { icon: startIcon }).bindPopup("<b>Start of Track</b>");
  const endMarker = L.marker(endPoint, { icon: endIcon }).bindPopup("<b>End of Track</b>");
  
  // 4. Group all layers together.
  trackFeatureGroup.value = L.featureGroup([geoJsonLayer, startMarker, endMarker]);
  
  // 5. Add to map and zoom to fit.
  trackFeatureGroup.value.addTo(map.value);
  map.value.fitBounds(trackFeatureGroup.value.getBounds(), { padding: [50, 50] });
};

onMounted(() => {
  if (mapContainer.value) {
    map.value = L.map(mapContainer.value).setView([46.8182, 8.2275], 7); // Center on Switzerland
    
    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
      attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
    }).addTo(map.value);

    isMapInitialized.value = true;
  }
});
</script>

<style scoped>
/* All styles from before can remain exactly the same */
.map-view-container {
  display: flex;
  flex-direction: column;
  height: 90vh; /* Use slightly less than 100 to account for header/footer */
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

.content-wrapper {
  flex-grow: 1;
  display: flex;
  flex-direction: column;
  min-height: 0; /* Important for flex-grow to work correctly */
}

.map-container {
  min-height: 400px;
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
.error {
  color: #721c24;
  background-color: #f8d7da;
  border: 1px solid #f5c6cb;
}

/* Debug Panel (optional) */
.debug-panel {
  margin-top: 20px;
  padding: 15px;
  border: 1px solid #ffc107;
  border-radius: 8px;
  background-color: #fff3cd;
}
.debug-panel h3 {
  margin-top: 0;
  color: #856404;
}
.debug-panel pre {
  white-space: pre-wrap;
  word-wrap: break-word;
  background-color: #ffffff;
  padding: 10px;
  border-radius: 4px;
  max-height: 300px;
  overflow-y: auto;
}
</style>