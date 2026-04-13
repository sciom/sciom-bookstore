import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import apiClient from '../api/client'

export const useAuthStore = defineStore('auth', () => {
  const user = ref(null)
  const accessToken = ref(localStorage.getItem('access_token'))
  const refreshToken = ref(localStorage.getItem('refresh_token'))

  const isAuthenticated = computed(() => !!accessToken.value)
  const isAdmin = computed(() => user.value?.role === 'admin')
  const isOrderManager = computed(() => user.value?.role === 'order_manager' || user.value?.role === 'admin')

  async function login(email, password) {
    try {
      const response = await apiClient.post('/auth/login', { email, password })
      const { access_token, refresh_token } = response.data

      accessToken.value = access_token
      refreshToken.value = refresh_token

      localStorage.setItem('access_token', access_token)
      localStorage.setItem('refresh_token', refresh_token)

      await fetchUser()
      return { success: true }
    } catch (error) {
      return {
        success: false,
        error: error.response?.data?.detail || 'Login failed',
      }
    }
  }

  async function register(userData) {
    try {
      await apiClient.post('/auth/register', userData)
      // Auto login after registration
      return await login(userData.email, userData.password)
    } catch (error) {
      return {
        success: false,
        error: error.response?.data?.detail || 'Registration failed',
      }
    }
  }

  async function fetchUser() {
    try {
      // This endpoint would need to be added to backend
      const response = await apiClient.get('/users/me')
      user.value = response.data
    } catch (error) {
      console.error('Failed to fetch user:', error)
    }
  }

  function logout() {
    user.value = null
    accessToken.value = null
    refreshToken.value = null

    localStorage.removeItem('access_token')
    localStorage.removeItem('refresh_token')
  }

  async function checkAuth() {
    if (accessToken.value) {
      await fetchUser()
    }
  }

  return {
    user,
    isAuthenticated,
    isAdmin,
    isOrderManager,
    login,
    register,
    logout,
    checkAuth,
    fetchUser,
  }
})
