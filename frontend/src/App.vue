<template>
  <!-- Listen for the custom event from the Navbar -->
  <Navbar @open-upload-modal="isUploadModalVisible = true" />

  <main class="main-content">
    <!-- Pass the event down to the current view -->
    <RouterView @upload-successful="onUploadSuccess" />
  </main>

  <!-- Render the modal here and control its visibility -->
  <UploadModal 
    :show="isUploadModalVisible" 
    @close="isUploadModalVisible = false"
    @upload-successful="onUploadSuccess"
  />
</template>

<script setup>
import { ref } from 'vue';
import { RouterView, useRouter } from 'vue-router';
import Navbar from './components/Navbar.vue';
import UploadModal from './components/UploadModal.vue';

const isUploadModalVisible = ref(false);
const router = useRouter();

// This function will be called when the modal emits a success event
const onUploadSuccess = (newTrack) => {
  isUploadModalVisible.value = false;
  // Navigate to the map view and pass the new track ID as a query param
  // This is a robust way to signal to the MapView that it needs to load a new track.
  router.push({ path: '/', query: { newTrackId: newTrack.id } });
};
</script>

<style>
/* Global styles (no change from before) */
*, *::before, *::after {
  box-sizing: border-box;
  margin: 0;
  font-weight: normal;
}
body {
  background: #f0f2f5;
  font-family: Inter, -apple-system, sans-serif;
}
#app {
  display: flex;
  flex-direction: column;
  min-height: 100vh;
}
.main-content {
  flex-grow: 1;
}
</style>