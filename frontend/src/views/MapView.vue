<template>
  <div class="map-view-container">
    
    <div class="controls">
      <h2>Upload GPX File</h2>
      <p>Select a GPX file from your computer to begin the analysis.</p>
      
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

      <!-- NEW: Display loading and response messages -->
      <div v-if="isLoading" class="status-message loading">
        Processing file, please wait...
      </div>
      <div v-if="uploadResponse" class="status-message response">
        <p><strong>Backend Response:</strong></p>
        <pre>{{ uploadResponse }}</pre>
      </div>
    </div>

    <div ref="mapContainer" class="map-container"></div>
  </div>
</template>

<script setup>
import { onMounted, ref } from 'vue';
import L from 'leaflet';
import 'leaflet/dist/leaflet.css';
import axios from 'axios'; // <-- Import axios

// --- State Management Refs ---
const mapContainer = ref(null);
const isLoading = ref(false); // To track if a file is currently being processed
const uploadResponse = ref(null); // To store the response from the backend

// --- Backend API URL ---
// It's good practice to define this in one place.
const API_URL = 'http://127.0.0.1:8000/api/process-gpx/';


// --- UPDATED: File Upload Handler ---
const handleFileUpload = async (event) => {
  const file = event.target.files[0];
  if (!file) return;

  // Reset previous state
  isLoading.value = true;
  uploadResponse.value = null;

  // Create a FormData object to send the file
  const formData = new FormData();
  formData.append('file', file); // The key 'file' must match the backend parameter name

  try {
    // Use axios to send a POST request
    const response = await axios.post(API_URL, formData, {
      headers: {
        'Content-Type': 'multipart/form-data'
      }
    });

    // Store the successful response data
    uploadResponse.value = response.data;
    console.log("Success:", response.data);

  } catch (error) {
    // Store the error message
    uploadResponse.value = {
      error: "An error occurred during upload.",
      message: error.response?.data?.detail || error.message
    };
    console.error("Error uploading file:", error);
  } finally {
    // This block will run whether the request succeeded or failed
    isLoading.value = false;
  }
};


// --- onMounted (no changes) ---
onMounted(() => {
  if (mapContainer.value) {
    const map = L.map(mapContainer.value).setView([51.505, -0.09], 13);
    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
      attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
    }).addTo(map);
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

/* NEW: Styles for status messages */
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
.response {
  background-color: #e9e9e9;
  border: 1px solid #d6d6d6;
}
.response pre {
  white-space: pre-wrap;
  word-wrap: break-word;
  margin: 0;
  background: #fff;
  padding: 10px;
  border-radius: 4px;
}
</style>