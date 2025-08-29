<template>
  <div class="chart-container">
    <h3>Elevation Profile</h3>
    <div ref="plotlyChart" class="plotly-chart"></div>
  </div>
</template>

<script setup>
import { ref, watch, onMounted } from 'vue';
import Plotly from 'plotly.js/dist/plotly-basic.min.js'; // Use the basic bundle for faster loading

// Define the props this component accepts
const props = defineProps({
  profileData: {
    type: Array,
    required: true,
    default: () => []
  }
});

const plotlyChart = ref(null);

// This function contains the core Plotly logic
const drawChart = () => {
  if (!plotlyChart.value || props.profileData.length === 0) return;

  // Extract data for plotting
  const distances = props.profileData.map(p => p.distance / 1000); // Convert to km
  const elevations = props.profileData.map(p => p.elevation);

  // Calculate a dynamic Y-axis range ---
  const minElevation = Math.min(...elevations);
  const maxElevation = Math.max(...elevations);
  const elevationSpan = maxElevation - minElevation;
  
  // Add some padding (e.g., 10%) above and below the actual range
  const yAxisRange = [
    minElevation - elevationSpan * 0.1,
    maxElevation + elevationSpan * 0.1
  ];

  // Define the plot trace
  const trace = {
    x: distances,
    y: elevations,
    type: 'scatter',
    mode: 'lines',
    fill: 'tozeroy', // Fill the area under the line
    fillcolor: 'rgba(227, 34, 20, 0.3)',
    line: {
      color: '#e32214',
      width: 2
    }
  };

  // Define the layout of the plot
  const layout = {
    xaxis: {
      title: 'Distance (km)',
      gridcolor: '#e9e9e9'
    },
    yaxis: {
      title: 'Elevation (m)',
      gridcolor: '#e9e9e9',
      // Tell Plotly to use our calculated range instead of starting from zero
      range: yAxisRange 
    },
    margin: { l: 50, r: 20, t: 20, b: 40 },
    paper_bgcolor: '#f9f9f9',
    plot_bgcolor: '#ffffff',
  };
  
  // Use Plotly to draw the chart
  Plotly.newPlot(plotlyChart.value, [trace], layout, {responsive: true});
};

// Use a 'watch' to automatically redraw the chart whenever the profileData prop changes
watch(() => props.profileData, () => {
  drawChart();
});

// Also draw the chart when the component is first mounted (in case there's initial data)
onMounted(() => {
  drawChart();
});
</script>

<style scoped>
.chart-container {
  padding: 15px;
  border: 1px solid #ccc;
  border-radius: 8px;
  background-color: #f9f9f9;
  margin-top: 20px;
}
.plotly-chart {
  width: 100%;
  height: 300px; /* Define a height for the chart */
}
</style>