<template>
  <div class="app-layout">
    <!-- The new Track List Panel on the left -->
    <TrackListPanel
      :tracks="trackList"
      :selected-track-id="selectedTrackId"
      @track-selected="displayTrack"
    />
    
    <!-- The main content area on the right -->
    <div class="main-content">
      <div class="controls">
        <!-- ... The upload controls are now simpler ... -->
        <h2>Upload New GPX File</h2>
        <input type="file" @change="handleFileUpload" :disabled="isLoading"/>
        <div v-if="isLoading" class="status-message loading">
          Uploading and processing...
        </div>
        <div v-if="uploadError" class="status-message error">
           <p><strong>Error:</strong> {{ uploadError }}</p>
        </div>
      </div>

      <div class="content-wrapper">
        <div ref="mapContainer" class="map-container">
          <!-- Placeholder for when no track is selected -->
          <div v-if="!selectedTrackId" class="map-placeholder">
            <p>Select a track from the list to view it here</p>
          </div>
        </div>
        <StatsPanel v-if="statisticsData" :stats-data="statisticsData"/>
        <ElevationChart v-if="elevationData.length > 0" :profile-data="elevationData"/>
      </div>
    </div>
  </div>
</template>

<script setup>
import { onMounted, ref } from 'vue';
import L from 'leaflet';
import 'leaflet/dist/leaflet.css';
import axios from 'axios';
import TrackListPanel from '@/components/TrackListPanel.vue';
import StatsPanel from '@/components/StatsPanel.vue';
import ElevationChart from '@/components/ElevationChart.vue';

// --- State Refs ---
const trackList = ref([]);
const selectedTrackId = ref(null);
const statisticsData = ref(null);
const elevationData = ref([]);
const isLoading = ref(false);
const uploadError = ref(null);
const map = ref(null);
const trackFeatureGroup = ref(null);

// --- API URLs ---
const TRACKS_API_URL = 'http://127.0.0.1:8000/api/tracks/';

// --- Functions ---

// Fetches the list of all tracks from the backend
const fetchTrackList = async () => {
  try {
    const response = await axios.get(TRACKS_API_URL);
    trackList.value = response.data;
  } catch (error) {
    console.error("Failed to fetch track list:", error);
    uploadError.value = "Could not load track list from server.";
  }
};

// Handles the new file upload
const handleFileUpload = async (event) => {
  const file = event.target.files[0];
  if (!file) return;

  isLoading.value = true;
  uploadError.value = null;

  const formData = new FormData();
  formData.append('file', file);

  try {
    const response = await axios.post(TRACKS_API_URL, formData);
    const newTrack = response.data;

    // Add the new track to the top of our list
    trackList.value.unshift(newTrack);

    // Automatically display the new track
    await displayTrack(newTrack.id);

  } catch (error) {
    uploadError.value = error.response?.data?.detail || "Upload failed.";
  } finally {
    isLoading.value = false;
    event.target.value = '';
  }
};

// Fetches and displays a specific track's data
const displayTrack = async (trackId) => {
  if (!trackId) return;

  isLoading.value = true;
  selectedTrackId.value = trackId;

  // Clear previous data
  if (trackFeatureGroup.value) trackFeatureGroup.value.remove();
  statisticsData.value = null;
  elevationData.value = [];

  try {
    const response = await axios.get(`${TRACKS_API_URL}${trackId}`);
    const geojsonData = response.data;
    const properties = geojsonData.features[0].properties;

    drawTrackOnMap(geojsonData);
    statisticsData.value = properties.statistics;
    elevationData.value = properties.elevation_profile;

  } catch (error) {
    uploadError.value = `Failed to load track ${trackId}.`;
  } finally {
    isLoading.value = false;
  }
};

// --- Map Drawing Logic ---
const startIcon = L.icon({ iconUrl: '/marker-start.png', iconSize: [32, 32], iconAnchor: [16, 32] });
const endIcon = L.icon({ iconUrl: '/marker-end.png', iconSize: [32, 32], iconAnchor: [16, 32] });

const drawTrackOnMap = (geojsonData) => {
  if (!map.value) return;

  const geoJsonLayer = L.geoJSON(geojsonData, { style: { color: '#e32214', weight: 3 } });
  const coordinates = geojsonData.features[0].geometry.coordinates;
  const startPoint = [...coordinates[0]].reverse();
  const endPoint = [...coordinates[coordinates.length - 1]].reverse();
  const startMarker = L.marker(startPoint, { icon: startIcon }).bindPopup("<b>Start</b>");
  const endMarker = L.marker(endPoint, { icon: endIcon }).bindPopup("<b>End</b>");
  
  trackFeatureGroup.value = L.featureGroup([geoJsonLayer, startMarker, endMarker]);
  trackFeatureGroup.value.addTo(map.value);
  map.value.fitBounds(trackFeatureGroup.value.getBounds(), { padding: [50, 50] });
};

// --- Lifecycle Hook ---
onMounted(() => {
  // Initialize map
  const mapContainer = document.querySelector('.map-container');
  if (mapContainer) {
    map.value = L.map(mapContainer).setView([46.8, 8.2], 7);
    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
      attribution: '&copy; OpenStreetMap contributors'
    }).addTo(map.value);
  }
  // Fetch the initial list of tracks
  fetchTrackList();
});
</script>

<style scoped>
.app-layout {
  display: flex;
  height: calc(100vh - 120px); /* Adjust based on your App.vue header/footer height */
}
.main-content {
  flex-grow: 1;
  display: flex;
  flex-direction: column;
  padding: 20px;
  overflow-y: auto;
}
.controls {
  padding: 15px;
  border: 1px solid #ccc;
  border-radius: 8px;
  background-color: #f9f9f9;
  margin-bottom: 20px;
}
.content-wrapper {
  flex-grow: 1;
  display: flex;
  flex-direction: column;
  min-height: 0;
}
.map-container {
  position: relative; /* For placeholder */
  min-height: 400px;
  flex-grow: 1;
  border-radius: 8px;
  border: 1px solid #ccc;
  background-color: #e9e9e9;
}
.map-placeholder {
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  color: #888;
  font-size: 1.2rem;
}
.status-message { margin-top: 15px; /* ... */ }
.loading { color: #004085; background-color: #cce5ff; }
.error { color: #721c24; background-color: #f8d7da; }
</style>