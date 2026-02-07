import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import apiClient from '../api/client'

export const useBooksStore = defineStore('books', () => {
  const books = ref([])
  const currentBook = ref(null)
  const categories = ref([])
  const loading = ref(false)
  const error = ref(null)

  const totalBooks = computed(() => books.value.length)

  async function fetchBooks(params = {}) {
    loading.value = true
    error.value = null

    try {
      const response = await apiClient.get('/books/', { params })
      books.value = response.data
      return response.data
    } catch (err) {
      error.value = err.response?.data?.detail || 'Failed to fetch books'
      throw err
    } finally {
      loading.value = false
    }
  }

  async function fetchBook(bookId) {
    loading.value = true
    error.value = null

    try {
      const response = await apiClient.get(`/books/${bookId}`)
      currentBook.value = response.data
      return response.data
    } catch (err) {
      error.value = err.response?.data?.detail || 'Failed to fetch book'
      throw err
    } finally {
      loading.value = false
    }
  }

  async function fetchCategories() {
    try {
      const response = await apiClient.get('/books/categories')
      categories.value = response.data.categories
      return response.data.categories
    } catch (err) {
      console.error('Failed to fetch categories:', err)
      return []
    }
  }

  async function createBook(bookData) {
    try {
      const response = await apiClient.post('/books/', bookData)
      books.value.unshift(response.data)
      return { success: true, data: response.data }
    } catch (err) {
      return {
        success: false,
        error: err.response?.data?.detail || 'Failed to create book',
      }
    }
  }

  async function updateBook(bookId, bookData) {
    try {
      const response = await apiClient.put(`/books/${bookId}`, bookData)
      const index = books.value.findIndex((b) => b.id === bookId)
      if (index !== -1) {
        books.value[index] = response.data
      }
      return { success: true, data: response.data }
    } catch (err) {
      return {
        success: false,
        error: err.response?.data?.detail || 'Failed to update book',
      }
    }
  }

  async function deleteBook(bookId) {
    try {
      await apiClient.delete(`/books/${bookId}`)
      books.value = books.value.filter((b) => b.id !== bookId)
      return { success: true }
    } catch (err) {
      return {
        success: false,
        error: err.response?.data?.detail || 'Failed to delete book',
      }
    }
  }

  async function uploadBookCover(bookId, file) {
    try {
      const formData = new FormData()
      formData.append('file', file)

      const response = await apiClient.post(`/books/${bookId}/cover`, formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      })

      return { success: true, data: response.data }
    } catch (err) {
      return {
        success: false,
        error: err.response?.data?.detail || 'Failed to upload cover',
      }
    }
  }

  return {
    books,
    currentBook,
    categories,
    loading,
    error,
    totalBooks,
    fetchBooks,
    fetchBook,
    fetchCategories,
    createBook,
    updateBook,
    deleteBook,
    uploadBookCover,
  }
})
