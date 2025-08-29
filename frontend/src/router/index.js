import { createRouter, createWebHistory } from 'vue-router'
import MapView from '../views/MapView.vue' // <-- Import our new component

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/',
      name: 'home',
      component: MapView // <-- Use our new component for the home route
    },
    // You can remove the default '/about' route if you wish
    // {
    //   path: '/about',
    //   name: 'about',
    //   component: () => import('../views/AboutView.vue')
    // }
  ]
})

export default router