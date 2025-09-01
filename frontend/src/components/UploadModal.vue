<template>
  <!-- 
    The v-if="show" directive ensures this entire block is only in the DOM when needed.
    The @click.self modifier on the overlay ensures the modal only closes when clicking
    the background, not the content box itself.
  -->
  <div v-if="show" class="modal-overlay" @click.self="closeModal">
    
    <!-- The main content box of the modal -->
    <div class="modal-content">
      <button class="close-button" @click="closeModal" aria-label="Close modal">&times;</button>
      
      <h3>Upload New GPX Activity</h3>

      <!-- This section is shown by default -->
      <div v-if="!isLoading">
        <p>Select a .gpx file from your device to save and analyze.</p>
        
        <div class="file-input-container">
          <input type="file" id="modal-file-input" accept=".gpx" @change="onFileSelected" />
        </div>

        <button 
          class="upload-action-btn" 
          @click="uploadFile" 
          :disabled="!selectedFile"
        >
          Upload
        </button>
      </div>

      <!-- Status messages are shown conditionally -->
      <div v-if="isLoading" class="status-message loading">
        Uploading and processing, please wait...
      </div>
      <div v-if="uploadError" class="status-message error">
        <strong>Error:</strong> {{ uploadError }}
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue';
import axios from 'axios';

// --- Props & Emits ---

// The 'show' prop allows the parent component (App.vue) to control if the modal is visible.
defineProps({
  show: {
    type: Boolean,
    default: false
  }
});

// The 'emits' define the custom events this component can send back to its parent.
const emit = defineEmits(['close', 'upload-successful']);


// --- State Management ---
const selectedFile = ref(null);
const isLoading = ref(false);
const uploadError = ref(null);
const API_URL = 'http://127.0.0.1:8000/api/tracks/'; // The endpoint for creating new tracks


// --- Component Logic ---

// When a user selects a file from the dialog, store it in our state.
const onFileSelected = (event) => {
  selectedFile.value = event.target.files[0];
  uploadError.value = null; // Clear any previous errors
};

// This is the core function that sends the file to the backend.
const uploadFile = async () => {
  if (!selectedFile.value) return;

  isLoading.value = true;
  uploadError.value = null;

  const formData = new FormData();
  formData.append('file', selectedFile.value);

  try {
    // Make the POST request to the backend
    const response = await axios.post(API_URL, formData);
    const newTrack = response.data;

    // On success, emit the 'upload-successful' event with the new track's data.
    // App.vue is listening for this event.
    emit('upload-successful', newTrack);

  } catch (error) {
    // If something goes wrong, store the error message to display to the user.
    uploadError.value = error.response?.data?.detail || "An unknown error occurred during upload.";
    console.error("Upload failed:", error);
  } finally {
    // This will run regardless of success or failure
    isLoading.value = false;
  }
};

// This function resets the component's state and tells the parent to hide the modal.
const closeModal = () => {
  emit('close');
  // Wait a moment for the closing animation before resetting, which is better UX.
  setTimeout(() => {
    selectedFile.value = null;
    uploadError.value = null;
    isLoading.value = false;
  }, 300);
};
</script>

<style scoped>
.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background-color: rgba(0, 0, 0, 0.6);
  display: flex;
  justify-content: center;
  align-items: center;
  z-index: 1000;
  transition: opacity 0.3s ease;
}

.modal-content {
  background: white;
  padding: 2rem 2.5rem;
  border-radius: 8px;
  width: 90%;
  max-width: 500px;
  position: relative;
  box-shadow: 0 5px 15px rgba(0,0,0,0.3);
  transition: all 0.3s ease;
}

.close-button {
  position: absolute;
  top: 10px;
  right: 15px;
  border: none;
  background: none;
  font-size: 2.2rem;
  line-height: 1;
  color: #aaa;
  cursor: pointer;
  transition: color 0.2s;
}
.close-button:hover {
  color: #333;
}

.modal-content h3 {
  margin-top: 0;
  margin-bottom: 1rem;
  color: #333;
}

.modal-content p {
  margin-bottom: 1.5rem;
  color: #666;
}

.file-input-container {
  margin-bottom: 1rem;
}

.upload-action-btn {
  padding: 12px 24px;
  background-color: #fc4c02;
  color: white;
  border: none;
  border-radius: 5px;
  cursor: pointer;
  font-size: 1rem;
  font-weight: 500;
  transition: background-color 0.2s;
}

.upload-action-btn:hover {
  background-color: #e04400;
}

.upload-action-btn:disabled {
  background-color: #ccc;
  cursor: not-allowed;
}

.status-message {
  margin-top: 15px;
  padding: 10px;
  border-radius: 5px;
  font-weight: 500;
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
</style>