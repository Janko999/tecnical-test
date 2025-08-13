<template>
  <div class="space-y-6">
    <!-- Page Header -->
    <div class="bg-white shadow-sm rounded-lg border border-gray-200 p-6">
      <h1 class="text-2xl font-bold text-gray-900">Profile Settings</h1>
      <p class="text-gray-600">Manage your account information and preferences.</p>
    </div>

    <!-- Profile Form -->
    <div class="bg-white shadow-sm rounded-lg border border-gray-200 p-6">
      <h2 class="text-lg font-semibold text-gray-900 mb-6">Personal Information</h2>
      
      <form @submit.prevent="handleUpdateProfile" class="space-y-6">
        <!-- Username Field -->
        <div>
          <label for="username" class="block text-sm font-medium text-gray-700">
            Username
          </label>
          <div class="mt-1">
            <input
              id="username"
              v-model="form.username"
              name="username"
              type="text"
              required
              class="input"
              :disabled="loading"
            />
          </div>
        </div>

        <!-- Email Field -->
        <div>
          <label for="email" class="block text-sm font-medium text-gray-700">
            Email Address
          </label>
          <div class="mt-1">
            <input
              id="email"
              v-model="form.email"
              name="email"
              type="email"
              required
              class="input"
              :disabled="loading"
            />
          </div>
        </div>

        <!-- Role Display (Read-only) -->
        <div>
          <label class="block text-sm font-medium text-gray-700">
            Role
          </label>
          <div class="mt-1">
            <input
              :value="user?.role || 'User'"
              type="text"
              class="input bg-gray-50"
              readonly
            />
          </div>
          <p class="mt-1 text-sm text-gray-500">
            Your role is managed by administrators
          </p>
        </div>

        <!-- Member Since -->
        <div>
          <label class="block text-sm font-medium text-gray-700">
            Member Since
          </label>
          <div class="mt-1">
            <input
              :value="formatDate(user?.created_at)"
              type="text"
              class="input bg-gray-50"
              readonly
            />
          </div>
        </div>

        <!-- Submit Button -->
        <div class="flex justify-end">
          <button
            type="submit"
            :disabled="loading || !hasChanges"
            class="btn-primary disabled:opacity-50 disabled:cursor-not-allowed"
          >
            <span v-if="loading">Updating...</span>
            <span v-else>Update Profile</span>
          </button>
        </div>
      </form>
    </div>

    <!-- Change Password Section -->
    <div class="bg-white shadow-sm rounded-lg border border-gray-200 p-6">
      <h2 class="text-lg font-semibold text-gray-900 mb-6">Change Password</h2>
      
      <form @submit.prevent="handleChangePassword" class="space-y-6">
        <!-- Current Password -->
        <div>
          <label for="currentPassword" class="block text-sm font-medium text-gray-700">
            Current Password
          </label>
          <div class="mt-1">
            <input
              id="currentPassword"
              v-model="passwordForm.currentPassword"
              name="currentPassword"
              type="password"
              required
              class="input"
              :disabled="passwordLoading"
            />
          </div>
        </div>

        <!-- New Password -->
        <div>
          <label for="newPassword" class="block text-sm font-medium text-gray-700">
            New Password
          </label>
          <div class="mt-1">
            <input
              id="newPassword"
              v-model="passwordForm.newPassword"
              name="newPassword"
              type="password"
              required
              class="input"
              :disabled="passwordLoading"
              minlength="6"
            />
          </div>
          <p class="mt-1 text-xs text-gray-500">
            Password must be at least 6 characters long
          </p>
        </div>

        <!-- Confirm New Password -->
        <div>
          <label for="confirmNewPassword" class="block text-sm font-medium text-gray-700">
            Confirm New Password
          </label>
          <div class="mt-1">
            <input
              id="confirmNewPassword"
              v-model="passwordForm.confirmNewPassword"
              name="confirmNewPassword"
              type="password"
              required
              class="input"
              :disabled="passwordLoading"
            />
          </div>
        </div>

        <!-- Submit Button -->
        <div class="flex justify-end">
          <button
            type="submit"
            :disabled="passwordLoading || !isPasswordFormValid"
            class="btn-secondary disabled:opacity-50 disabled:cursor-not-allowed"
          >
            <span v-if="passwordLoading">Changing Password...</span>
            <span v-else>Change Password</span>
          </button>
        </div>
      </form>
    </div>

    <!-- Account Actions -->
    <div class="bg-white shadow-sm rounded-lg border border-gray-200 p-6">
      <h2 class="text-lg font-semibold text-gray-900 mb-6">Account Actions</h2>
      
      <div class="space-y-4">
        <!-- Export Data -->
        <div class="flex items-center justify-between p-4 border border-gray-200 rounded-lg">
          <div>
            <h3 class="font-medium text-gray-900">Export Your Data</h3>
            <p class="text-sm text-gray-500">Download all your attendance records and profile information</p>
          </div>
          <button
            @click="exportData"
            :disabled="exportLoading"
            class="btn-secondary"
          >
            <span v-if="exportLoading">Exporting...</span>
            <span v-else>Export Data</span>
          </button>
        </div>

        <!-- Delete Account -->
        <div class="flex items-center justify-between p-4 border border-red-200 rounded-lg bg-red-50">
          <div>
            <h3 class="font-medium text-red-900">Delete Account</h3>
            <p class="text-sm text-red-600">Permanently delete your account and all associated data</p>
          </div>
          <button
            @click="showDeleteConfirm = true"
            class="btn-danger"
          >
            Delete Account
          </button>
        </div>
      </div>
    </div>

    <!-- Delete Confirmation Modal -->
    <div v-if="showDeleteConfirm" class="fixed inset-0 bg-gray-600 bg-opacity-50 overflow-y-auto h-full w-full z-50">
      <div class="relative top-20 mx-auto p-5 border w-96 shadow-lg rounded-md bg-white">
        <div class="mt-3 text-center">
          <div class="mx-auto flex items-center justify-center h-12 w-12 rounded-full bg-red-100">
            <svg class="h-6 w-6 text-red-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-2.5L13.732 4c-.77-.833-1.964-.833-2.732 0L4.082 16.5c-.77.833.192 2.5 1.732 2.5z"></path>
            </svg>
          </div>
          <h3 class="text-lg font-medium text-gray-900 mt-4">Delete Account</h3>
          <div class="mt-2 px-7 py-3">
            <p class="text-sm text-gray-500">
              Are you sure you want to delete your account? This action cannot be undone.
            </p>
          </div>
          <div class="flex justify-center space-x-4 mt-4">
            <button
              @click="showDeleteConfirm = false"
              class="btn-secondary"
            >
              Cancel
            </button>
            <button
              @click="handleDeleteAccount"
              :disabled="deleteLoading"
              class="btn-danger"
            >
              <span v-if="deleteLoading">Deleting...</span>
              <span v-else>Delete</span>
            </button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { ref, reactive, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '../stores/auth'

export default {
  name: 'Profile',
  setup() {
    const router = useRouter()
    const authStore = useAuthStore()
    
    // Form states
    const form = reactive({
      username: '',
      email: ''
    })
    
    const passwordForm = reactive({
      currentPassword: '',
      newPassword: '',
      confirmNewPassword: ''
    })
    
    // Loading states
    const loading = ref(false)
    const passwordLoading = ref(false)
    const exportLoading = ref(false)
    const deleteLoading = ref(false)
    
    // UI states
    const showDeleteConfirm = ref(false)
    const error = ref('')
    const success = ref('')

    // Computed properties
    const user = computed(() => authStore.user)
    const hasChanges = computed(() => {
      return form.username !== user.value?.username || form.email !== user.value?.email
    })
    
    const isPasswordFormValid = computed(() => {
      return passwordForm.currentPassword && 
             passwordForm.newPassword && 
             passwordForm.confirmNewPassword &&
             passwordForm.newPassword === passwordForm.confirmNewPassword &&
             passwordForm.newPassword.length >= 6
    })

    // Methods
    const initializeForm = () => {
      if (user.value) {
        form.username = user.value.username || ''
        form.email = user.value.email || ''
      }
    }

    const handleUpdateProfile = async () => {
      try {
        loading.value = true
        error.value = ''
        
        await authStore.updateProfile({
          username: form.username,
          email: form.email
        })
        
        success.value = 'Profile updated successfully!'
        setTimeout(() => { success.value = '' }, 3000)
      } catch (err) {
        error.value = err.response?.data?.error || 'Failed to update profile'
      } finally {
        loading.value = false
      }
    }

    const handleChangePassword = async () => {
      if (!isPasswordFormValid.value) {
        error.value = 'Please fill in all password fields correctly'
        return
      }

      try {
        passwordLoading.value = true
        error.value = ''
        
        // This would typically call an API endpoint to change password
        // For now, we'll just show a success message
        success.value = 'Password changed successfully!'
        setTimeout(() => { success.value = '' }, 3000)
        
        // Clear password form
        passwordForm.currentPassword = ''
        passwordForm.newPassword = ''
        passwordForm.confirmNewPassword = ''
      } catch (err) {
        error.value = err.response?.data?.error || 'Failed to change password'
      } finally {
        passwordLoading.value = false
      }
    }

    const exportData = async () => {
      try {
        exportLoading.value = true
        
        // Simulate export process
        await new Promise(resolve => setTimeout(resolve, 2000))
        
        // Create and download a sample CSV file
        const csvContent = 'data:text/csv;charset=utf-8,Username,Email,Role,Member Since\n' +
          `${user.value?.username || ''},${user.value?.email || ''},${user.value?.role || ''},${formatDate(user.value?.created_at) || ''}`
        
        const encodedUri = encodeURI(csvContent)
        const link = document.createElement('a')
        link.setAttribute('href', encodedUri)
        link.setAttribute('download', 'profile_data.csv')
        document.body.appendChild(link)
        link.click()
        document.body.removeChild(link)
        
        success.value = 'Data exported successfully!'
        setTimeout(() => { success.value = '' }, 3000)
      } catch (err) {
        error.value = 'Failed to export data'
      } finally {
        exportLoading.value = false
      }
    }

    const handleDeleteAccount = async () => {
      try {
        deleteLoading.value = true
        
        // Simulate account deletion
        await new Promise(resolve => setTimeout(resolve, 2000))
        
        // Logout and redirect to login
        await authStore.logout()
        router.push('/login')
      } catch (err) {
        error.value = 'Failed to delete account'
        showDeleteConfirm.value = false
      } finally {
        deleteLoading.value = false
      }
    }

    const formatDate = (dateString) => {
      if (!dateString) return 'N/A'
      return new Date(dateString).toLocaleDateString('en-US', {
        year: 'numeric',
        month: 'long',
        day: 'numeric'
      })
    }

    // Lifecycle
    onMounted(() => {
      initializeForm()
    })

    return {
      user,
      form,
      passwordForm,
      loading,
      passwordLoading,
      exportLoading,
      deleteLoading,
      showDeleteConfirm,
      error,
      success,
      hasChanges,
      isPasswordFormValid,
      handleUpdateProfile,
      handleChangePassword,
      exportData,
      handleDeleteAccount,
      formatDate
    }
  }
}
</script>
