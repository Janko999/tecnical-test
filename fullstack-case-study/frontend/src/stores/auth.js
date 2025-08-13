import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { useRouter } from 'vue-router'
import api from '../services/api'

export const useAuthStore = defineStore('auth', () => {
  const router = useRouter()
  
  // State
  const user = ref(null)
  const token = ref(localStorage.getItem('token') || null)
  const loading = ref(false)

  // Getters
  const isAuthenticated = computed(() => !!user.value && !!token.value)
  const userRole = computed(() => user.value?.role || 'user')

  // Actions
  const login = async (credentials) => {
    try {
      loading.value = true
      const response = await api.post('/auth/login', credentials)
      
      const { user: userData, token: authToken } = response.data
      
      // Store token and user data
      token.value = authToken
      user.value = userData
      localStorage.setItem('token', authToken)
      
      // Set auth header for future requests
      api.defaults.headers.common['Authorization'] = `Bearer ${authToken}`
      
      return { success: true, user: userData }
    } catch (error) {
      console.error('Login failed:', error)
      throw error
    } finally {
      loading.value = false
    }
  }

  const register = async (userData) => {
    try {
      loading.value = true
      const response = await api.post('/auth/register', userData)
      
      const { user: newUser, token: authToken } = response.data
      
      // Store token and user data
      token.value = authToken
      user.value = newUser
      localStorage.setItem('token', authToken)
      
      // Set auth header for future requests
      api.defaults.headers.common['Authorization'] = `Bearer ${authToken}`
      
      return { success: true, user: newUser }
    } catch (error) {
      console.error('Registration failed:', error)
      throw error
    } finally {
      loading.value = false
    }
  }

  const logout = async () => {
    try {
      // Call logout endpoint if available
      if (token.value) {
        await api.post('/auth/logout')
      }
    } catch (error) {
      console.error('Logout request failed:', error)
    } finally {
      // Clear local state regardless of API call success
      clearAuth()
      router.push('/login')
    }
  }

  const checkAuth = async () => {
    if (!token.value) {
      return false
    }

    try {
      // Set auth header
      api.defaults.headers.common['Authorization'] = `Bearer ${token.value}`
      
      // Verify token by calling protected endpoint
      const response = await api.get('/auth/profile')
      user.value = response.data
      return true
    } catch (error) {
      console.error('Auth check failed:', error)
      clearAuth()
      return false
    }
  }

  const clearAuth = () => {
    user.value = null
    token.value = null
    localStorage.removeItem('token')
    delete api.defaults.headers.common['Authorization']
  }

  const updateProfile = async (profileData) => {
    try {
      loading.value = true
      const response = await api.put('/auth/profile', profileData)
      user.value = { ...user.value, ...response.data }
      return { success: true, user: user.value }
    } catch (error) {
      console.error('Profile update failed:', error)
      throw error
    } finally {
      loading.value = false
    }
  }

  const refreshToken = async () => {
    try {
      const response = await api.post('/auth/refresh')
      const { token: newToken } = response.data
      
      token.value = newToken
      localStorage.setItem('token', newToken)
      api.defaults.headers.common['Authorization'] = `Bearer ${newToken}`
      
      return true
    } catch (error) {
      console.error('Token refresh failed:', error)
      clearAuth()
      return false
    }
  }

  // Initialize auth state
  if (token.value) {
    checkAuth()
  }

  return {
    // State
    user,
    token,
    loading,
    
    // Getters
    isAuthenticated,
    userRole,
    
    // Actions
    login,
    register,
    logout,
    checkAuth,
    updateProfile,
    refreshToken
  }
})
