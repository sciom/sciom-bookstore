import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import apiClient from '../api/client'

export const useEnrollmentsStore = defineStore('enrollments', () => {
  const enrollments = ref([])
  const currentEnrollment = ref(null)
  const loading = ref(false)
  const error = ref(null)

  const totalEnrollments = computed(() => enrollments.value.length)
  const activeEnrollments = computed(() =>
    enrollments.value.filter((e) => e.status === 'active')
  )
  const completedEnrollments = computed(() =>
    enrollments.value.filter((e) => e.status === 'completed')
  )

  async function fetchEnrollments() {
    loading.value = true
    error.value = null

    try {
      const response = await apiClient.get('/enrollments/')
      enrollments.value = response.data
      return response.data
    } catch (err) {
      error.value = err.response?.data?.detail || 'Failed to fetch enrollments'
      throw err
    } finally {
      loading.value = false
    }
  }

  async function fetchEnrollment(enrollmentId) {
    loading.value = true
    error.value = null

    try {
      const response = await apiClient.get(`/enrollments/${enrollmentId}`)
      currentEnrollment.value = response.data
      return response.data
    } catch (err) {
      error.value = err.response?.data?.detail || 'Failed to fetch enrollment'
      throw err
    } finally {
      loading.value = false
    }
  }

  async function enroll(courseId) {
    loading.value = true
    error.value = null

    try {
      const response = await apiClient.post('/enrollments/', { course_id: courseId })
      enrollments.value.unshift(response.data)
      return { success: true, data: response.data }
    } catch (err) {
      error.value = err.response?.data?.detail || 'Failed to enroll in course'
      return {
        success: false,
        error: err.response?.data?.detail || 'Failed to enroll in course',
      }
    } finally {
      loading.value = false
    }
  }

  async function updateProgress(enrollmentId, moduleIndex, completed) {
    try {
      const response = await apiClient.put(`/enrollments/${enrollmentId}/progress`, {
        module_index: moduleIndex,
        completed: completed,
      })

      // Update in local state
      const index = enrollments.value.findIndex((e) => e.id === enrollmentId)
      if (index !== -1) {
        enrollments.value[index] = response.data
      }
      if (currentEnrollment.value?.id === enrollmentId) {
        currentEnrollment.value = response.data
      }

      return { success: true, data: response.data }
    } catch (err) {
      return {
        success: false,
        error: err.response?.data?.detail || 'Failed to update progress',
      }
    }
  }

  async function cancelEnrollment(enrollmentId) {
    try {
      await apiClient.delete(`/enrollments/${enrollmentId}`)
      enrollments.value = enrollments.value.filter((e) => e.id !== enrollmentId)
      return { success: true }
    } catch (err) {
      return {
        success: false,
        error: err.response?.data?.detail || 'Failed to cancel enrollment',
      }
    }
  }

  function isEnrolled(courseId) {
    return enrollments.value.some(
      (e) => e.course_id === courseId && e.status !== 'cancelled'
    )
  }

  function getEnrollmentForCourse(courseId) {
    return enrollments.value.find(
      (e) => e.course_id === courseId && e.status !== 'cancelled'
    )
  }

  return {
    enrollments,
    currentEnrollment,
    loading,
    error,
    totalEnrollments,
    activeEnrollments,
    completedEnrollments,
    fetchEnrollments,
    fetchEnrollment,
    enroll,
    updateProgress,
    cancelEnrollment,
    isEnrolled,
    getEnrollmentForCourse,
  }
})
