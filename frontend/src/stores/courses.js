import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import apiClient from '../api/client'

export const useCoursesStore = defineStore('courses', () => {
  const courses = ref([])
  const currentCourse = ref(null)
  const categories = ref([])
  const levels = ref(['beginner', 'intermediate', 'advanced'])
  const loading = ref(false)
  const error = ref(null)

  const totalCourses = computed(() => courses.value.length)

  async function fetchCourses(params = {}) {
    loading.value = true
    error.value = null

    try {
      const response = await apiClient.get('/courses/', { params })
      courses.value = response.data
      return response.data
    } catch (err) {
      error.value = err.response?.data?.detail || 'Failed to fetch courses'
      throw err
    } finally {
      loading.value = false
    }
  }

  async function fetchCourse(courseId) {
    loading.value = true
    error.value = null

    try {
      const response = await apiClient.get(`/courses/${courseId}`)
      currentCourse.value = response.data
      return response.data
    } catch (err) {
      error.value = err.response?.data?.detail || 'Failed to fetch course'
      throw err
    } finally {
      loading.value = false
    }
  }

  async function fetchCategories() {
    try {
      const response = await apiClient.get('/courses/categories')
      categories.value = response.data.categories
      return response.data.categories
    } catch (err) {
      console.error('Failed to fetch categories:', err)
      return []
    }
  }

  async function fetchLevels() {
    try {
      const response = await apiClient.get('/courses/levels')
      levels.value = response.data.levels
      return response.data.levels
    } catch (err) {
      console.error('Failed to fetch levels:', err)
      return levels.value
    }
  }

  async function createCourse(courseData) {
    try {
      const response = await apiClient.post('/courses/', courseData)
      courses.value.unshift(response.data)
      return { success: true, data: response.data }
    } catch (err) {
      return {
        success: false,
        error: err.response?.data?.detail || 'Failed to create course',
      }
    }
  }

  async function updateCourse(courseId, courseData) {
    try {
      const response = await apiClient.put(`/courses/${courseId}`, courseData)
      const index = courses.value.findIndex((c) => c.id === courseId)
      if (index !== -1) {
        courses.value[index] = response.data
      }
      return { success: true, data: response.data }
    } catch (err) {
      return {
        success: false,
        error: err.response?.data?.detail || 'Failed to update course',
      }
    }
  }

  async function deleteCourse(courseId) {
    try {
      await apiClient.delete(`/courses/${courseId}`)
      courses.value = courses.value.filter((c) => c.id !== courseId)
      return { success: true }
    } catch (err) {
      return {
        success: false,
        error: err.response?.data?.detail || 'Failed to delete course',
      }
    }
  }

  async function uploadCourseThumbnail(courseId, file) {
    try {
      const formData = new FormData()
      formData.append('file', file)

      const response = await apiClient.post(`/courses/${courseId}/thumbnail`, formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      })

      return { success: true, data: response.data }
    } catch (err) {
      return {
        success: false,
        error: err.response?.data?.detail || 'Failed to upload thumbnail',
      }
    }
  }

  return {
    courses,
    currentCourse,
    categories,
    levels,
    loading,
    error,
    totalCourses,
    fetchCourses,
    fetchCourse,
    fetchCategories,
    fetchLevels,
    createCourse,
    updateCourse,
    deleteCourse,
    uploadCourseThumbnail,
  }
})
