<template>
  <div class="space-y-6">
    <!-- Page Header -->
    <div class="bg-white shadow-sm rounded-lg border border-gray-200 p-6">
      <h1 class="text-2xl font-bold text-gray-900">Attendance Tracker</h1>
      <p class="text-gray-600">Use face recognition to mark your attendance in and out.</p>
    </div>

    <!-- Camera Section -->
    <div class="bg-white shadow-sm rounded-lg border border-gray-200 p-6">
      <h2 class="text-lg font-semibold text-gray-900 mb-4">Face Recognition</h2>
      
      <div class="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <!-- Camera Feed -->
        <div class="space-y-4">
          <div class="relative">
            <video
              ref="video"
              class="w-full h-64 bg-gray-100 rounded-lg border-2 border-gray-300"
              autoplay
              muted
              playsinline
            ></video>
            
            <!-- Camera Overlay -->
            <div v-if="isCameraActive" class="absolute inset-0 flex items-center justify-center">
              <div class="text-center text-white">
                <div class="w-16 h-16 border-4 border-white border-t-transparent rounded-full animate-spin mx-auto mb-2"></div>
                <p class="text-sm">Position your face in the center</p>
              </div>
            </div>
            
            <!-- Face Detection Box -->
            <div
              v-if="faceDetected"
              class="absolute border-2 border-green-500 rounded-lg"
              :style="faceBoxStyle"
            ></div>
          </div>
          
          <!-- Camera Controls -->
          <div class="flex space-x-3">
            <button
              @click="startCamera"
              :disabled="isCameraActive"
              class="btn-primary disabled:opacity-50"
            >
              <svg class="w-4 h-4 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 10l4.553-2.276A1 1 0 0121 8.618v6.764a1 1 0 01-1.447.894L15 14M5 18h8a2 2 0 002-2V8a2 2 0 00-2-2H5a2 2 0 00-2 2v8a2 2 0 002 2z"></path>
              </svg>
              Start Camera
            </button>
            
            <button
              @click="stopCamera"
              :disabled="!isCameraActive"
              class="btn-secondary disabled:opacity-50"
            >
              <svg class="w-4 h-4 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12"></path>
              </svg>
              Stop Camera
            </button>
            
            <button
              @click="capturePhoto"
              :disabled="!isCameraActive"
              class="btn-success disabled:opacity-50"
            >
              <svg class="w-4 h-4 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M3 9a2 2 0 012-2h.93a2 2 0 001.664-.89l.812-1.22A2 2 0 0110.07 4h3.86a2 2 0 011.664.89l.812 1.22A2 2 0 0018.07 7H19a2 2 0 012 2v9a2 2 0 01-2 2H5a2 2 0 01-2-2V9z"></path>
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 13a3 3 0 11-6 0 3 3 0 016 0z"></path>
              </svg>
              Capture
            </button>
          </div>
        </div>

        <!-- Attendance Actions -->
        <div class="space-y-4">
          <!-- Current Status -->
          <div class="p-4 bg-gray-50 rounded-lg">
            <h3 class="font-medium text-gray-900 mb-2">Current Status</h3>
            <div class="flex items-center space-x-2">
              <div
                class="w-3 h-3 rounded-full"
                :class="currentStatus === 'checked-in' ? 'bg-green-500' : 'bg-gray-400'"
              ></div>
              <span class="text-sm text-gray-600">
                {{ currentStatus === 'checked-in' ? 'Currently checked in' : 'Not checked in' }}
              </span>
            </div>
            <p v-if="lastCheckIn" class="text-xs text-gray-500 mt-1">
              Last check-in: {{ formatTime(lastCheckIn) }}
            </p>
          </div>

          <!-- Check In/Out Buttons -->
          <div class="space-y-3">
            <button
              @click="markAttendance('check-in')"
              :disabled="loading || currentStatus === 'checked-in'"
              class="btn-success w-full disabled:opacity-50"
            >
              <svg class="w-4 h-4 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z"></path>
              </svg>
              Check In
            </button>
            
            <button
              @click="markAttendance('check-out')"
              :disabled="loading || currentStatus !== 'checked-in'"
              class="btn-secondary w-full disabled:opacity-50"
            >
              <svg class="w-4 h-4 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M17 16l4-4m0 0l-4-4m4 4H7m6 4v1a3 3 0 01-3 3H6a3 3 0 01-3-3V7a3 3 0 013-3h4a3 3 0 013 3v1"></path>
              </svg>
              Check Out
            </button>
          </div>

          <!-- Manual Entry -->
          <div class="border-t pt-4">
            <h3 class="font-medium text-gray-900 mb-2">Manual Entry</h3>
            <div class="space-y-3">
              <select
                v-model="manualEntry.type"
                class="input"
              >
                <option value="check-in">Check In</option>
                <option value="check-out">Check Out</option>
              </select>
              
              <input
                v-model="manualEntry.notes"
                type="text"
                placeholder="Add notes (optional)"
                class="input"
              />
              
              <button
                @click="manualAttendance"
                :disabled="loading"
                class="btn-primary w-full"
              >
                Submit Manual Entry
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Recent Attendance -->
    <div class="bg-white shadow-sm rounded-lg border border-gray-200 p-6">
      <h2 class="text-lg font-semibold text-gray-900 mb-4">Recent Attendance</h2>
      
      <div v-if="loading" class="space-y-4">
        <div v-for="i in 3" :key="i" class="flex items-center space-x-4">
          <div class="w-10 h-10 bg-gray-200 rounded-full animate-pulse"></div>
          <div class="flex-1 space-y-2">
            <div class="h-4 bg-gray-200 rounded animate-pulse"></div>
            <div class="h-3 bg-gray-200 rounded w-3/4 animate-pulse"></div>
          </div>
        </div>
      </div>
      
      <div v-else-if="recentAttendance.length === 0" class="text-center py-8">
        <svg class="mx-auto h-12 w-12 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 5H7a2 2 0 00-2 2v10a2 2 0 002 2h8a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2"></path>
        </svg>
        <h3 class="mt-2 text-sm font-medium text-gray-900">No attendance records</h3>
        <p class="mt-1 text-sm text-gray-500">Your attendance records will appear here.</p>
      </div>
      
      <div v-else class="space-y-4">
        <div
          v-for="record in recentAttendance"
          :key="record.id"
          class="flex items-center space-x-4 p-3 rounded-lg hover:bg-gray-50 transition-colors"
        >
          <div class="w-10 h-10 bg-blue-100 rounded-full flex items-center justify-center">
            <svg class="w-5 h-5 text-blue-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z"></path>
            </svg>
          </div>
          <div class="flex-1">
            <p class="text-sm font-medium text-gray-900">
              {{ record.type === 'check-in' ? 'Checked In' : 'Checked Out' }}
            </p>
            <p class="text-sm text-gray-500">{{ formatTime(record.timestamp) }}</p>
            <p v-if="record.notes" class="text-xs text-gray-400">{{ record.notes }}</p>
          </div>
          <div class="text-right">
            <span
              class="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium"
              :class="record.type === 'check-in' ? 'bg-green-100 text-green-800' : 'bg-blue-100 text-blue-800'"
            >
              {{ record.type }}
            </span>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { ref, reactive, onMounted, onUnmounted } from 'vue'
import { useAuthStore } from '../stores/auth'
import { attendanceAPI } from '../services/api'

export default {
  name: 'AttendanceTracker',
  setup() {
    const authStore = useAuthStore()
    
    // Camera state
    const video = ref(null)
    const isCameraActive = ref(false)
    const faceDetected = ref(false)
    const faceBoxStyle = ref({})
    
    // Attendance state
    const loading = ref(false)
    const currentStatus = ref('not-checked-in')
    const lastCheckIn = ref(null)
    const recentAttendance = ref([])
    
    // Manual entry
    const manualEntry = reactive({
      type: 'check-in',
      notes: ''
    })
    
    // Camera methods
    const startCamera = async () => {
      try {
        const stream = await navigator.mediaDevices.getUserMedia({
          video: { facingMode: 'user' }
        })
        
        if (video.value) {
          video.value.srcObject = stream
          isCameraActive.value = true
          
          // Simulate face detection after a delay
          setTimeout(() => {
            faceDetected.value = true
            faceBoxStyle.value = {
              top: '20%',
              left: '20%',
              width: '60%',
              height: '60%'
            }
          }, 2000)
        }
      } catch (error) {
        console.error('Failed to start camera:', error)
        if (window.toast) {
          window.toast.error('Failed to start camera. Please check permissions.')
        }
      }
    }
    
    const stopCamera = () => {
      if (video.value && video.value.srcObject) {
        const tracks = video.value.srcObject.getTracks()
        tracks.forEach(track => track.stop())
        video.value.srcObject = null
      }
      isCameraActive.value = false
      faceDetected.value = false
    }
    
    const capturePhoto = () => {
      if (!isCameraActive.value) return
      
      // Simulate photo capture
      if (window.toast) {
        window.toast.success('Photo captured successfully!')
      }
    }
    
    // Attendance methods
    const markAttendance = async (type) => {
      try {
        loading.value = true
        
        // Simulate API call
        await new Promise(resolve => setTimeout(resolve, 1000))
        
        const attendanceData = {
          type,
          timestamp: new Date().toISOString(),
          method: 'face-recognition',
          notes: ''
        }
        
        // Update local state
        if (type === 'check-in') {
          currentStatus.value = 'checked-in'
          lastCheckIn.value = attendanceData.timestamp
        } else {
          currentStatus.value = 'not-checked-in'
        }
        
        // Add to recent attendance
        recentAttendance.value.unshift({
          id: Date.now(),
          ...attendanceData
        })
        
        if (window.toast) {
          window.toast.success(`${type === 'check-in' ? 'Checked in' : 'Checked out'} successfully!`)
        }
      } catch (error) {
        console.error('Failed to mark attendance:', error)
        if (window.toast) {
          window.toast.error('Failed to mark attendance. Please try again.')
        }
      } finally {
        loading.value = false
      }
    }
    
    const manualAttendance = async () => {
      try {
        loading.value = true
        
        // Simulate API call
        await new Promise(resolve => setTimeout(resolve, 1000))
        
        const attendanceData = {
          type: manualEntry.type,
          timestamp: new Date().toISOString(),
          method: 'manual',
          notes: manualEntry.notes
        }
        
        // Update local state
        if (manualEntry.type === 'check-in') {
          currentStatus.value = 'checked-in'
          lastCheckIn.value = attendanceData.timestamp
        } else {
          currentStatus.value = 'not-checked-in'
        }
        
        // Add to recent attendance
        recentAttendance.value.unshift({
          id: Date.now(),
          ...attendanceData
        })
        
        // Clear form
        manualEntry.notes = ''
        
        if (window.toast) {
          window.toast.success('Manual attendance recorded successfully!')
        }
      } catch (error) {
        console.error('Failed to record manual attendance:', error)
        if (window.toast) {
          window.toast.error('Failed to record attendance. Please try again.')
        }
      } finally {
        loading.value = false
      }
    }
    
    const fetchRecentAttendance = async () => {
      try {
        const response = await attendanceAPI.getAttendance({ limit: 10 })
        recentAttendance.value = response.data.attendance || []
      } catch (error) {
        console.error('Failed to fetch recent attendance:', error)
      }
    }
    
    const formatTime = (timestamp) => {
      return new Date(timestamp).toLocaleString('en-US', {
        month: 'short',
        day: 'numeric',
        hour: '2-digit',
        minute: '2-digit'
      })
    }
    
    // Lifecycle
    onMounted(() => {
      fetchRecentAttendance()
    })
    
    onUnmounted(() => {
      stopCamera()
    })
    
    return {
      video,
      isCameraActive,
      faceDetected,
      faceBoxStyle,
      loading,
      currentStatus,
      lastCheckIn,
      recentAttendance,
      manualEntry,
      startCamera,
      stopCamera,
      capturePhoto,
      markAttendance,
      manualAttendance,
      formatTime
    }
  }
}
</script>
