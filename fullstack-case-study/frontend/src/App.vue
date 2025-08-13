<template>
  <div id="app" class="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100">
    <!-- Offline Indicator -->
    <Transition name="slide-down">
      <div v-if="!isOnline" class="bg-red-500 text-white text-center py-2 px-4 fixed top-0 left-0 right-0 z-50">
        ⚠️ You are currently offline. Some features may not work.
      </div>
    </Transition>

    <!-- Loading Screen -->
    <div v-if="loading" class="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100 flex items-center justify-center">
      <div class="text-center">
        <div class="w-16 h-16 border-4 border-blue-500 border-t-transparent rounded-full animate-spin mx-auto mb-4"></div>
        <h2 class="text-xl font-semibold text-gray-700">Loading...</h2>
      </div>
    </div>

    <!-- Main Content -->
    <div v-else>
      <!-- Navigation -->
      <Navbar v-if="user" />

      <!-- Router View -->
      <main class="max-w-7xl mx-auto py-6 sm:px-6 lg:px-8">
        <router-view />
      </main>
    </div>

    <!-- Toast Notifications -->
    <ToastContainer />
  </div>
</template>

<script>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useAuthStore } from './stores/auth'
import Navbar from './components/Navbar.vue'
import ToastContainer from './components/ToastContainer.vue'

export default {
  name: 'App',
  components: {
    Navbar,
    ToastContainer
  },
  setup() {
    const router = useRouter()
    const route = useRoute()
    const authStore = useAuthStore()
    
    const isOnline = ref(navigator.onLine)
    const loading = ref(true)

    // Online/Offline handlers
    const handleOnline = () => {
      isOnline.value = true
    }

    const handleOffline = () => {
      isOnline.value = false
    }

    // Check authentication status
    const checkAuth = async () => {
      try {
        await authStore.checkAuth()
      } catch (error) {
        console.error('Auth check failed:', error)
      } finally {
        loading.value = false
      }
    }

    // Lifecycle
    onMounted(() => {
      window.addEventListener('online', handleOnline)
      window.addEventListener('offline', handleOffline)
      checkAuth()
    })

    onUnmounted(() => {
      window.removeEventListener('online', handleOnline)
      window.removeEventListener('offline', handleOffline)
    })

    return {
      user: computed(() => authStore.user),
      loading,
      isOnline
    }
  }
}
</script>

<style>
@import 'tailwindcss/base';
@import 'tailwindcss/components';
@import 'tailwindcss/utilities';

/* Custom animations */
.animate-spin {
  animation: spin 1s linear infinite;
}

@keyframes spin {
  from {
    transform: rotate(0deg);
  }
  to {
    transform: rotate(360deg);
  }
}

/* Transition animations */
.slide-down-enter-active,
.slide-down-leave-active {
  transition: all 0.3s ease;
}

.slide-down-enter-from {
  transform: translateY(-100%);
}

.slide-down-leave-to {
  transform: translateY(-100%);
}

/* Page transitions */
.page-enter-active,
.page-leave-active {
  transition: all 0.3s ease;
}

.page-enter-from {
  opacity: 0;
  transform: translateY(20px);
}

.page-leave-to {
  opacity: 0;
  transform: translateY(-20px);
}
</style>
