<template>
  <div class="stats-panel">
    <div class="stat-item">
      <span class="value">{{ statsData.total_distance_km }} km</span>
      <span class="label">Distance</span>
    </div>
    <div class="stat-item">
      <span class="value">{{ statsData.total_time_str }}</span>
      <span class="label">Time</span>
    </div>
    <div class="stat-item">
      <span class="value">{{ statsData.avg_speed_kph }} km/h</span>
      <span class="label">Avg Speed</span>
    </div>
    <div class="stat-item">
      <span class="value">{{ statsData.total_ascent_m }} m</span>
      <span class="label">Total Ascent</span>
    </div>
  </div>
</template>

<script setup>
defineProps({
  statsData: {
    type: Object,
    required: true
  }
});
</script>

<style scoped>
.stats-panel {
  display: flex;
  justify-content: space-around;
  align-items: center;
  padding: 15px;
  border: 1px solid #ccc;
  border-radius: 8px;
  background-color: #f9f9f9;
  margin-bottom: 20px;
  box-shadow: 0 2px 4px rgba(0,0,0,0.1);
}

.stat-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  text-align: center;
  padding: 0 10px;
}

.value {
  font-size: 1.5rem;
  font-weight: 500;
  color: #1a1a1a;
  line-height: 1.2;
}

.label {
  font-size: 0.9rem;
  color: #666;
}
</style>