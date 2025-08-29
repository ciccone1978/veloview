<template>
  <header class="app-header">
    <h1>Veloview</h1>
    <p>GPX Analysis & Elevation Profiling</p>
  </header>

  <main class="main-content">
    <!-- This is where your pages (like MapView) will be rendered -->
    <RouterView />
  </main>

  <footer class="app-footer">
    <p>&copy; 2025 Veloview</p>
  </footer>
</template>

<script setup>
import { RouterView } from 'vue-router'
</script>

<style>
/* 
  Global styles for your entire application.
  Note: We are NOT using 'scoped' here because we want these
  styles to apply everywhere.
*/

/* A modern CSS reset */
*, *::before, *::after {
  box-sizing: border-box;
  margin: 0;
  font-weight: normal;
}

body {
  min-height: 100vh;
  color: #2c3e50;
  background: #f0f2f5;
  line-height: 1.6;
  font-family: Inter, -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, 'Fira Sans', 'Droid Sans', 'Helvetica Neue', sans-serif;
  font-size: 15px;
  text-rendering: optimizeLegibility;
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
}

#app {
  display: flex;
  flex-direction: column;
  min-height: 100vh;
}

.app-header {
  background-color: #ffffff;
  padding: 1rem 2rem;
  border-bottom: 1px solid #e0e0e0;
  text-align: center;
}

.app-header h1 {
  font-weight: 600;
  color: #1a1a1a;
}

.main-content {
  flex-grow: 1; /* This makes the main content area fill the available space */
}

.app-footer {
  text-align: center;
  padding: 1rem;
  font-size: 0.9rem;
  color: #666;
  background-color: #ffffff;
  border-top: 1px solid #e0e0e0;
}

</style>