<template>
  <div class="app-layout">
    <TrackListPanel
      :tracks="trackList"
      :selected-track-id="selectedTrackId"
      @track-selected="displayTrack"
    />
    
    <div class="main-content">
      <div v-if="isLoading" class="status-message loading">
        Loading Track...
      </div>
      <div v-if="viewError" class="status-message error">
         <p><strong>Error:</strong> {{ viewError }}</p>
      </div>

      <div class="content-wrapper">
        <div ref="mapContainer" class="map-container">
          <div v-if="!selectedTrackId && !isLoading" class="map-placeholder">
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
import { onMounted, ref, watch } from 'vue';
import { useRoute } from 'vue-router';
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
const viewError = ref(null); // Renamed from uploadError
const map = ref(null);
const trackFeatureGroup = ref(null);
const route = useRoute(); // Hook to access the current route's properties

const TRACKS_API_URL = 'http://127.0.0.1:8000/api/tracks/';

// --- Functions ---

const fetchTrackList = async () => {
  try {
    const response = await axios.get(TRACKS_API_URL);
    trackList.value = response.data;
  } catch (error) {
    viewError.value = "Could not load track list from server.";
  }
};

const displayTrack = async (trackId) => {
  if (!trackId) return;

  isLoading.value = true;
  selectedTrackId.value = trackId;
  viewError.value = null;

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
    viewError.value = `Failed to load track data.`;
  } finally {
    isLoading.value = false;
  }
};

// --- Map Drawing Logic (no changes) ---
const startIcon = L.icon({ iconUrl: '/marker-start.png', iconSize: [32, 32], iconAnchor: [16, 32] });
const endIcon = L.icon({ iconUrl: '/marker-end.png', iconSize: [32, 32], iconAnchor: [16, 32] });

const drawTrackOnMap = (geojsonData) => {
  // ... (This function remains exactly the same as before)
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

// --- Lifecycle and Watcher Hooks ---

// Watch for changes in the route's query parameters
watch(() => route.query.newTrackId, (newId) => {
  if (newId) {
    // A new track was just uploaded
    fetchTrackList(); // Refresh the track list
    displayTrack(newId); // Immediately display the new track
  }
});

onMounted(async () => {
  const mapContainer = document.querySelector('.map-container');
  if (mapContainer) {
    map.value = L.map(mapContainer).setView([46.8, 8.2], 7);
    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
      attribution: '&copy; OpenStreetMap contributors'
    }).addTo(map.value);
  }
  // Fetch the initial list and check if we need to display a new track right away
  await fetchTrackList();
  if (route.query.newTrackId) {
    await displayTrack(route.query.newTrackId);
  }
});
</script>

<style scoped>
  /* The styles are very similar, just some class names might have changed */
  /* This is the same layout as the last time we edited this file */
  .app-layout { display: flex; height: calc(100vh - 60px); }
  .main-content { flex-grow: 1; display: flex; flex-direction: column; padding: 20px; overflow-y: auto; }
  .controls { padding: 15px; border: 1px solid #ccc; border-radius: 8px; background-color: #f9f9f9; margin-bottom: 20px; }
  .content-wrapper { flex-grow: 1; display: flex; flex-direction: column; min-height: 0; }
  .map-container { position: relative; min-height: 400px; flex-grow: 1; border-radius: 8px; border: 1px solid #ccc; background-color: #e9e9e9; }
  .map-placeholder { position: absolute; top: 50%; left: 50%; transform: translate(-50%, -50%); color: #888; font-size: 1.2rem; }
  .status-message { margin-top: 15px; }
  .loading { color: #004085; background-color: #cce5ff; }
  .error { color: #721c24; background-color: #f8d7da; }
</style>