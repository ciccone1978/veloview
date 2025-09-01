<template>
  <nav class="navbar">
    <!-- Left Section: Branding -->
    <div class="nav-section left">
      <a href="/" class="logo">VeloView</a>
    </div>

    <!-- Middle Section: Navigation Links -->
    <div class="nav-section middle">
      <RouterLink to="/" class="nav-link">Dashboard</RouterLink>
      <RouterLink to="/" class="nav-link">Training</RouterLink>
      <RouterLink to="/" class="nav-link active">Maps</RouterLink>
    </div>

    <!-- Right Section: Actions & Profile -->
    <div class="nav-section right">
      <button class="action-btn">
        <font-awesome-icon :icon="['fas', 'bell']" />
      </button>
      <div class="profile-dropdown">
        <img src="/profile-placeholder.png" alt="Profile" class="profile-pic" />
        <font-awesome-icon :icon="['fas', 'chevron-down']" class="dropdown-arrow" />
      </div>
      <button class="upload-btn" @click="emit('open-upload-modal')">
        <font-awesome-icon :icon="['fas', 'plus']" />
      </button>
    </div>
  </nav>
</template>

<script setup>
import { RouterLink } from 'vue-router';
import { FontAwesomeIcon } from '@fortawesome/vue-fontawesome';

const emit = defineEmits(['open-upload-modal']);
</script>

<style scoped>
.navbar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0 2rem;
  height: 60px;
  background-color: #ffffff;
  border-bottom: 1px solid #e0e0e0;
  box-shadow: 0 2px 4px rgba(0,0,0,0.05);
}

.nav-section {
  display: flex;
  align-items: center;
}

/* Left Section */
.logo {
  font-size: 1.5rem;
  font-weight: bold;
  color: #fc4c02; /* Strava-like orange */
  text-decoration: none;
}

/* Middle Section */
.middle {
  gap: 2rem;
}
.nav-link {
  text-decoration: none;
  color: #555;
  font-weight: 500;
  padding: 20px 0;
  border-bottom: 2px solid transparent;
}
.nav-link.active,
.nav-link:hover {
  color: #1a1a1a;
  border-bottom-color: #fc4c02;
}

/* Right Section */
.right {
  gap: 1.5rem;
}
.action-btn, .upload-btn {
  background: none;
  border: none;
  cursor: pointer;
  font-size: 1.2rem;
  color: #555;
}
.action-btn:hover {
  color: #1a1a1a;
}

.profile-dropdown {
  display: flex;
  align-items: center;
  cursor: pointer;
}
.profile-pic {
  width: 32px;
  height: 32px;
  border-radius: 50%;
  border: 2px solid #ccc;
}
.dropdown-arrow {
  margin-left: 8px;
  font-size: 0.8rem;
}

.upload-btn {
  background-color: #fc4c02;
  color: white;
  border-radius: 50%;
  width: 32px;
  height: 32px;
  display: flex;
  justify-content: center;
  align-items: center;
  font-size: 1rem;
}
</style>