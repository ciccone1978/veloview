<template>
  <div class="track-list-panel">
    <h3 class="panel-title">My Tracks</h3>
    <ul v-if="tracks.length > 0" class="track-list">
      <li
        v-for="track in tracks"
        :key="track.id"
        @click="selectTrack(track.id)"
        class="track-item"
        :class="{ active: track.id === selectedTrackId }"
      >
        <span class="filename">{{ track.original_filename }}</span>
        <span class="timestamp">{{ formatTimestamp(track.upload_timestamp) }}</span>
      </li>
    </ul>
    <div v-else class="no-tracks">
      <p>No tracks uploaded yet. Use the upload button to add your first track.</p>
    </div>
  </div>
</template>

<script setup>
// Define the props and emits for this component
defineProps({
  tracks: {
    type: Array,
    required: true
  },
  selectedTrackId: {
    type: String,
    default: null
  }
});

const emit = defineEmits(['track-selected']);

// This function will be called when a track item is clicked
const selectTrack = (trackId) => {
  // It emits an event up to the parent component with the selected ID
  emit('track-selected', trackId);
};

// A helper function to make the timestamp more readable
const formatTimestamp = (isoString) => {
  const date = new Date(isoString);
  return date.toLocaleString(); // Formats to local date and time
};
</script>

<style scoped>
.track-list-panel {
  width: 300px;
  min-width: 250px;
  background-color: #f9f9f9;
  border-right: 1px solid #e0e0e0;
  display: flex;
  flex-direction: column;
  height: 100%;
}
.panel-title {
  padding: 15px;
  margin: 0;
  border-bottom: 1px solid #e0e0e0;
  text-align: center;
}
.track-list {
  list-style: none;
  padding: 0;
  margin: 0;
  overflow-y: auto;
}
.track-item {
  padding: 15px;
  border-bottom: 1px solid #e0e0e0;
  cursor: pointer;
  display: flex;
  flex-direction: column;
  transition: background-color 0.2s;
}
.track-item:hover {
  background-color: #f0f0f0;
}
.track-item.active {
  background-color: #cce5ff;
  border-left: 3px solid #007bff;
}
.filename {
  font-weight: 500;
  word-break: break-all;
}
.timestamp {
  font-size: 0.8rem;
  color: #666;
  margin-top: 5px;
}
.no-tracks {
  padding: 20px;
  text-align: center;
  color: #888;
}
</style>