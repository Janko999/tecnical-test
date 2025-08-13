<template>
  <Teleport to="body">
    <div class="fixed top-4 right-4 z-50 space-y-2">
      <TransitionGroup
        name="toast"
        tag="div"
        class="space-y-2"
      >
        <div
          v-for="toast in toasts"
          :key="toast.id"
          class="toast max-w-sm w-full bg-white shadow-lg rounded-lg pointer-events-auto ring-1 ring-black ring-opacity-5 overflow-hidden"
          :class="getToastClasses(toast.type)"
        >
          <div class="p-4">
            <div class="flex items-start">
              <div class="flex-shrink-0">
                <component :is="getIcon(toast.type)" class="h-5 w-5" :class="getIconClasses(toast.type)" />
              </div>
              <div class="ml-3 w-0 flex-1">
                <p class="text-sm font-medium text-gray-900">
                  {{ toast.message }}
                </p>
              </div>
              <div class="ml-4 flex flex-shrink-0">
                <button
                  @click="removeToast(toast.id)"
                  class="bg-white rounded-md inline-flex text-gray-400 hover:text-gray-600 focus:outline-none focus:ring-2 focus:ring-blue-500"
                >
                  <span class="sr-only">Close</span>
                  <svg class="h-5 w-5" viewBox="0 0 20 20" fill="currentColor">
                    <path fill-rule="evenodd" d="M4.293 4.293a1 1 0 011.414 0L10 8.586l4.293-4.293a1 1 0 111.414 1.414L11.414 10l4.293 4.293a1 1 0 01-1.414 1.414L10 11.414l-4.293 4.293a1 1 0 01-1.414-1.414L8.586 10 4.293 5.707a1 1 0 010-1.414z" clip-rule="evenodd" />
                  </svg>
                </button>
              </div>
            </div>
          </div>
          
          <!-- Progress bar -->
          <div class="h-1 bg-gray-200">
            <div
              class="h-full transition-all duration-300 ease-linear"
              :class="getProgressBarClasses(toast.type)"
              :style="{ width: `${toast.progress}%` }"
            ></div>
          </div>
        </div>
      </TransitionGroup>
    </div>
  </Teleport>
</template>

<script>
import { ref, onMounted, onUnmounted } from 'vue'

export default {
  name: 'ToastContainer',
  setup() {
    const toasts = ref([])
    let nextId = 1

    // Toast types
    const TOAST_TYPES = {
      SUCCESS: 'success',
      ERROR: 'error',
      WARNING: 'warning',
      INFO: 'info'
    }

    // Add toast
    const addToast = (message, type = TOAST_TYPES.INFO, duration = 5000) => {
      const id = nextId++
      const toast = {
        id,
        message,
        type,
        progress: 100,
        createdAt: Date.now()
      }
      
      toasts.value.push(toast)
      
      // Auto-remove toast
      if (duration > 0) {
        const progressInterval = setInterval(() => {
          const toastIndex = toasts.value.findIndex(t => t.id === id)
          if (toastIndex !== -1) {
            toasts.value[toastIndex].progress -= 100 / (duration / 100)
            
            if (toasts.value[toastIndex].progress <= 0) {
              removeToast(id)
              clearInterval(progressInterval)
            }
          }
        }, 100)
      }
      
      return id
    }

    // Remove toast
    const removeToast = (id) => {
      const index = toasts.value.findIndex(toast => toast.id === id)
      if (index !== -1) {
        toasts.value.splice(index, 1)
      }
    }

    // Get toast classes
    const getToastClasses = (type) => {
      const baseClasses = 'ring-1'
      switch (type) {
        case TOAST_TYPES.SUCCESS:
          return `${baseClasses} ring-green-500`
        case TOAST_TYPES.ERROR:
          return `${baseClasses} ring-red-500`
        case TOAST_TYPES.WARNING:
          return `${baseClasses} ring-yellow-500`
        case TOAST_TYPES.INFO:
          return `${baseClasses} ring-blue-500`
        default:
          return `${baseClasses} ring-gray-500`
      }
    }

    // Get icon
    const getIcon = (type) => {
      switch (type) {
        case TOAST_TYPES.SUCCESS:
          return 'CheckCircleIcon'
        case TOAST_TYPES.ERROR:
          return 'XCircleIcon'
        case TOAST_TYPES.WARNING:
          return 'ExclamationTriangleIcon'
        case TOAST_TYPES.INFO:
          return 'InformationCircleIcon'
        default:
          return 'InformationCircleIcon'
      }
    }

    // Get icon classes
    const getIconClasses = (type) => {
      switch (type) {
        case TOAST_TYPES.SUCCESS:
          return 'text-green-400'
        case TOAST_TYPES.ERROR:
          return 'text-red-400'
        case TOAST_TYPES.WARNING:
          return 'text-yellow-400'
        case TOAST_TYPES.INFO:
          return 'text-blue-400'
        default:
          return 'text-gray-400'
      }
    }

    // Get progress bar classes
    const getProgressBarClasses = (type) => {
      switch (type) {
        case TOAST_TYPES.SUCCESS:
          return 'bg-green-500'
        case TOAST_TYPES.ERROR:
          return 'bg-red-500'
        case TOAST_TYPES.WARNING:
          return 'bg-yellow-500'
        case TOAST_TYPES.INFO:
          return 'bg-blue-500'
        default:
          return 'bg-gray-500'
      }
    }

    // Expose methods globally
    onMounted(() => {
      window.toast = {
        success: (message, duration) => addToast(message, TOAST_TYPES.SUCCESS, duration),
        error: (message, duration) => addToast(message, TOAST_TYPES.ERROR, duration),
        warning: (message, duration) => addToast(message, TOAST_TYPES.WARNING, duration),
        info: (message, duration) => addToast(message, TOAST_TYPES.INFO, duration)
      }
    })

    onUnmounted(() => {
      delete window.toast
    })

    return {
      toasts,
      addToast,
      removeToast,
      getToastClasses,
      getIcon,
      getIconClasses,
      getProgressBarClasses
    }
  }
}
</script>

<style scoped>
/* Toast transitions */
.toast-enter-active,
.toast-leave-active {
  transition: all 0.3s ease;
}

.toast-enter-from {
  opacity: 0;
  transform: translateX(100%);
}

.toast-leave-to {
  opacity: 0;
  transform: translateX(100%);
}

.toast-move {
  transition: transform 0.3s ease;
}

/* Icon components */
.CheckCircleIcon {
  @apply h-5 w-5;
}

.XCircleIcon {
  @apply h-5 w-5;
}

.ExclamationTriangleIcon {
  @apply h-5 w-5;
}

.InformationCircleIcon {
  @apply h-5 w-5;
}
</style>
