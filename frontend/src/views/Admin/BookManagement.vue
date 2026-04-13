<template>
  <div class="book-management">
    <AdminNav />
    <div class="container py-4">
      <div class="header">
        <h1>Book Management</h1>
        <button class="btn btn-primary" @click="showAddModal = true">
          ➕ Add New Book
        </button>
      </div>

      <!-- Filters -->
      <div class="filters">
        <input
          type="text"
          v-model="searchQuery"
          placeholder="Search books..."
          class="form-input"
          @input="debouncedSearch"
        />
        <select v-model="categoryFilter" @change="fetchBooks" class="form-input">
          <option value="">All Categories</option>
          <option v-for="cat in categories" :key="cat" :value="cat">{{ cat }}</option>
        </select>
      </div>

      <!-- Books Table -->
      <div v-if="loading" class="loading">Loading books...</div>

      <div v-else-if="error" class="error-message">{{ error }}</div>

      <div v-else class="books-table-container">
        <table class="books-table">
          <thead>
            <tr>
              <th>Cover</th>
              <th>Title</th>
              <th>Author</th>
              <th>ISBN</th>
              <th>Category</th>
              <th>Price</th>
              <th>Stock</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="book in books" :key="book.id">
              <td>
                <img
                  v-if="book.cover_image"
                  :src="`http://localhost:8000/uploads/${book.cover_image}`"
                  :alt="book.title"
                  class="book-cover-thumb"
                />
                <div v-else class="no-cover">📚</div>
              </td>
              <td class="book-title">{{ book.title }}</td>
              <td>{{ book.author }}</td>
              <td>{{ book.isbn }}</td>
              <td><span class="category-badge">{{ book.category }}</span></td>
              <td class="price">€{{ book.price.toFixed(2) }}</td>
              <td>
                <span
                  class="stock-badge"
                  :class="{
                    'out-of-stock': book.stock === 0,
                    'low-stock': book.stock > 0 && book.stock <= 10
                  }"
                >
                  {{ book.stock }}
                </span>
              </td>
              <td class="actions">
                <button
                  class="btn-icon"
                  @click="editBook(book)"
                  title="Edit"
                >
                  ✏️
                </button>
                <button
                  class="btn-icon danger"
                  @click="confirmDelete(book)"
                  title="Delete"
                >
                  🗑️
                </button>
              </td>
            </tr>
          </tbody>
        </table>

        <div v-if="books.length === 0" class="no-books">
          No books found. Add your first book!
        </div>
      </div>

      <!-- Pagination -->
      <div class="pagination" v-if="books.length > 0">
        <button
          class="btn btn-outline btn-small"
          @click="prevPage"
          :disabled="currentPage === 1"
        >
          Previous
        </button>
        <span class="page-info">Page {{ currentPage }}</span>
        <button
          class="btn btn-outline btn-small"
          @click="nextPage"
          :disabled="books.length < pageSize"
        >
          Next
        </button>
      </div>
    </div>

    <!-- Add/Edit Modal -->
    <div v-if="showAddModal || showEditModal" class="modal-overlay" @click="closeModal">
      <div class="modal" @click.stop>
        <div class="modal-header">
          <h2>{{ showEditModal ? 'Edit Book' : 'Add New Book' }}</h2>
          <button class="close-btn" @click="closeModal">✕</button>
        </div>

        <form @submit.prevent="saveBook" class="book-form">
          <div class="form-group">
            <label class="form-label">Title *</label>
            <input
              type="text"
              v-model="bookForm.title"
              class="form-input"
              required
            />
          </div>

          <div class="form-group">
            <label class="form-label">Author *</label>
            <input
              type="text"
              v-model="bookForm.author"
              class="form-input"
              required
            />
          </div>

          <div class="form-row">
            <div class="form-group">
              <label class="form-label">ISBN *</label>
              <input
                type="text"
                v-model="bookForm.isbn"
                class="form-input"
                required
                :disabled="showEditModal"
              />
            </div>

            <div class="form-group">
              <label class="form-label">Category *</label>
              <input
                type="text"
                v-model="bookForm.category"
                class="form-input"
                required
              />
            </div>
          </div>

          <div class="form-row">
            <div class="form-group">
              <label class="form-label">Price (€) *</label>
              <input
                type="number"
                step="0.01"
                v-model="bookForm.price"
                class="form-input"
                required
              />
            </div>

            <div class="form-group">
              <label class="form-label">Stock *</label>
              <input
                type="number"
                v-model="bookForm.stock"
                class="form-input"
                required
              />
            </div>
          </div>

          <div class="form-group">
            <label class="form-label">Description</label>
            <textarea
              v-model="bookForm.description"
              class="form-input"
              rows="4"
            ></textarea>
          </div>

          <!-- Cover Image Upload -->
          <div class="form-group">
            <label class="form-label">Cover Image</label>
            
            <!-- Current Cover Preview -->
            <div v-if="bookForm.cover_image && !imagePreview" class="image-preview-container">
              <img
                :src="`http://localhost:8000/uploads/${bookForm.cover_image}`"
                alt="Current cover"
                class="image-preview"
              />
              <p class="current-image-label">Current Cover</p>
            </div>

            <!-- New Image Preview -->
            <div v-if="imagePreview" class="image-preview-container">
              <img :src="imagePreview" alt="New cover preview" class="image-preview" />
              <p class="current-image-label">New Cover (Preview)</p>
            </div>

            <!-- File Input -->
            <div class="file-input-wrapper">
              <input
                type="file"
                ref="fileInput"
                @change="handleFileSelect"
                accept="image/*"
                class="file-input"
                id="coverImageInput"
              />
              <label for="coverImageInput" class="file-input-label">
                📁 Choose Image
              </label>
              <span v-if="selectedFile" class="file-name">{{ selectedFile.name }}</span>
              <button
                v-if="selectedFile || bookForm.cover_image"
                type="button"
                class="btn-clear-image"
                @click="clearImage"
              >
                ✕
              </button>
            </div>
            <p class="form-hint">Recommended: 400x600px, PNG or JPG, max 5MB</p>
          </div>

          <div class="form-row">
            <div class="form-group">
              <label class="form-label">Publisher</label>
              <input
                type="text"
                v-model="bookForm.publisher"
                class="form-input"
              />
            </div>

            <div class="form-group">
              <label class="form-label">Publication Year</label>
              <input
                type="number"
                v-model="bookForm.publication_year"
                class="form-input"
              />
            </div>
          </div>

          <div class="form-row">
            <div class="form-group">
              <label class="form-label">Pages</label>
              <input
                type="number"
                v-model="bookForm.pages"
                class="form-input"
              />
            </div>

            <div class="form-group">
              <label class="form-label">Language</label>
              <input
                type="text"
                v-model="bookForm.language"
                class="form-input"
              />
            </div>
          </div>

          <div class="form-actions">
            <button type="button" class="btn btn-outline" @click="closeModal">
              Cancel
            </button>
            <button type="submit" class="btn btn-primary" :disabled="saving || uploadingImage">
              {{ uploadingImage ? 'Uploading Image...' : saving ? 'Saving...' : 'Save Book' }}
            </button>
          </div>
        </form>
      </div>
    </div>

    <!-- Delete Confirmation Modal -->
    <div v-if="showDeleteModal" class="modal-overlay" @click="showDeleteModal = false">
      <div class="modal modal-small" @click.stop>
        <div class="modal-header">
          <h2>Confirm Delete</h2>
          <button class="close-btn" @click="showDeleteModal = false">✕</button>
        </div>
        <div class="modal-body">
          <p>Are you sure you want to delete "{{ bookToDelete?.title }}"?</p>
          <p class="warning-text">This action cannot be undone.</p>
        </div>
        <div class="form-actions">
          <button class="btn btn-outline" @click="showDeleteModal = false">
            Cancel
          </button>
          <button class="btn btn-primary" style="background-color: #ed3c0d" @click="deleteBook">
            Delete
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import axios from 'axios'
import AdminNav from '../../components/AdminNav.vue'

const books = ref([])
const categories = ref([])
const loading = ref(true)
const error = ref(null)
const searchQuery = ref('')
const categoryFilter = ref('')
const currentPage = ref(1)
const pageSize = 20

const showAddModal = ref(false)
const showEditModal = ref(false)
const showDeleteModal = ref(false)
const bookToDelete = ref(null)
const saving = ref(false)

// Image upload
const selectedFile = ref(null)
const imagePreview = ref(null)
const fileInput = ref(null)
const uploadingImage = ref(false)

const bookForm = ref({
  title: '',
  author: '',
  isbn: '',
  category: '',
  price: 0,
  stock: 0,
  description: '',
  publisher: '',
  publication_year: null,
  pages: null,
  language: 'English'
})

let searchTimeout = null

const debouncedSearch = () => {
  clearTimeout(searchTimeout)
  searchTimeout = setTimeout(() => {
    fetchBooks()
  }, 500)
}

const fetchBooks = async () => {
  try {
    loading.value = true
    const params = {
      skip: (currentPage.value - 1) * pageSize,
      limit: pageSize
    }
    
    if (searchQuery.value) params.search = searchQuery.value
    if (categoryFilter.value) params.category = categoryFilter.value

    const token = localStorage.getItem('access_token')
    const response = await axios.get('http://localhost:8000/api/books/', {
      params,
      headers: { Authorization: `Bearer ${token}` }
    })
    books.value = response.data
  } catch (err) {
    error.value = 'Failed to load books'
    console.error('Fetch books error:', err)
  } finally {
    loading.value = false
  }
}

const fetchCategories = async () => {
  try {
    const response = await axios.get('http://localhost:8000/api/books/categories')
    categories.value = response.data.categories
  } catch (err) {
    console.error('Fetch categories error:', err)
  }
}

const editBook = (book) => {
  bookForm.value = { ...book }
  selectedFile.value = null
  imagePreview.value = null
  showEditModal.value = true
}

const confirmDelete = (book) => {
  bookToDelete.value = book
  showDeleteModal.value = true
}

const handleFileSelect = (event) => {
  const file = event.target.files[0]
  if (file) {
    // Validate file size (max 5MB)
    if (file.size > 5 * 1024 * 1024) {
      alert('File size must be less than 5MB')
      return
    }
    
    // Validate file type
    if (!file.type.startsWith('image/')) {
      alert('Please select an image file')
      return
    }
    
    selectedFile.value = file
    
    // Create preview
    const reader = new FileReader()
    reader.onload = (e) => {
      imagePreview.value = e.target.result
    }
    reader.readAsDataURL(file)
  }
}

const clearImage = () => {
  selectedFile.value = null
  imagePreview.value = null
  if (fileInput.value) {
    fileInput.value.value = ''
  }
  // If editing, also clear the existing cover_image
  if (showEditModal.value) {
    bookForm.value.cover_image = null
  }
}

const uploadCoverImage = async (bookId) => {
  if (!selectedFile.value) return true
  
  try {
    uploadingImage.value = true
    const formData = new FormData()
    formData.append('file', selectedFile.value)
    
    const token = localStorage.getItem('access_token')
    await axios.post(
      `http://localhost:8000/api/books/${bookId}/cover`,
      formData,
      {
        headers: {
          Authorization: `Bearer ${token}`,
          'Content-Type': 'multipart/form-data'
        }
      }
    )
    return true
  } catch (err) {
    console.error('Upload cover error:', err)
    alert('Failed to upload cover image')
    return false
  } finally {
    uploadingImage.value = false
  }
}

const deleteBook = async () => {
  try {
    const token = localStorage.getItem('access_token')
    await axios.delete(`http://localhost:8000/api/books/${bookToDelete.value.id}`, {
      headers: { Authorization: `Bearer ${token}` }
    })
    showDeleteModal.value = false
    bookToDelete.value = null
    await fetchBooks()
  } catch (err) {
    alert('Failed to delete book')
    console.error('Delete error:', err)
  }
}

const saveBook = async () => {
  try {
    saving.value = true
    const token = localStorage.getItem('access_token')
    
    let bookId
    
    if (showEditModal.value) {
      // Update existing book
      await axios.put(
        `http://localhost:8000/api/books/${bookForm.value.id}`,
        bookForm.value,
        { headers: { Authorization: `Bearer ${token}` } }
      )
      bookId = bookForm.value.id
    } else {
      // Create new book
      const response = await axios.post(
        'http://localhost:8000/api/books/',
        bookForm.value,
        { headers: { Authorization: `Bearer ${token}` } }
      )
      bookId = response.data.id
    }
    
    // Upload cover image if selected
    if (selectedFile.value) {
      const uploadSuccess = await uploadCoverImage(bookId)
      if (!uploadSuccess) {
        alert('Book saved but image upload failed. You can try uploading the image again by editing the book.')
      }
    }
    
    closeModal()
    await fetchBooks()
  } catch (err) {
    alert('Failed to save book')
    console.error('Save error:', err)
  } finally {
    saving.value = false
  }
}

const closeModal = () => {
  showAddModal.value = false
  showEditModal.value = false
  selectedFile.value = null
  imagePreview.value = null
  if (fileInput.value) {
    fileInput.value.value = ''
  }
  bookForm.value = {
    title: '',
    author: '',
    isbn: '',
    category: '',
    price: 0,
    stock: 0,
    description: '',
    publisher: '',
    publication_year: null,
    pages: null,
    language: 'English'
  }
}

const nextPage = () => {
  currentPage.value++
  fetchBooks()
}

const prevPage = () => {
  if (currentPage.value > 1) {
    currentPage.value--
    fetchBooks()
  }
}

onMounted(() => {
  fetchBooks()
  fetchCategories()
})
</script>

<style lang="scss" scoped>
@import '../../assets/styles/variables.scss';

.book-management {
  min-height: calc(100vh - 200px);
  background-color: $bg-light;
}

.header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: $spacing-lg;

  h1 {
    font-size: 2rem;
    color: $text-color;
  }
}

.filters {
  display: grid;
  grid-template-columns: 2fr 1fr;
  gap: $spacing-md;
  margin-bottom: $spacing-lg;

  @media (max-width: $breakpoint-mobile) {
    grid-template-columns: 1fr;
  }
}

.books-table-container {
  background: white;
  border-radius: $border-radius-lg;
  box-shadow: $shadow-sm;
  overflow-x: auto;
}

.books-table {
  width: 100%;
  border-collapse: collapse;

  thead {
    background: $bg-light;
    
    th {
      padding: $spacing-md;
      text-align: left;
      font-weight: 700;
      color: $text-color;
      font-size: $font-size-small;
      text-transform: uppercase;
      letter-spacing: 1px;
      border-bottom: 2px solid $border-color;
    }
  }

  tbody {
    tr {
      border-bottom: 1px solid $border-color;
      transition: background 0.2s ease;

      &:hover {
        background: $bg-light;
      }
    }

    td {
      padding: $spacing-md;
      color: $text-color;
      font-size: $font-size-base;
    }
  }
}

.book-cover-thumb {
  width: 50px;
  height: 70px;
  object-fit: cover;
  border-radius: $border-radius;
}

.no-cover {
  width: 50px;
  height: 70px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: $bg-gray;
  border-radius: $border-radius;
  font-size: 1.5rem;
}

.book-title {
  font-weight: 600;
  color: $text-color;
}

.category-badge {
  display: inline-block;
  padding: 4px 12px;
  background: $bg-light;
  color: $primary-color;
  border-radius: $border-radius-round;
  font-size: $font-size-small;
  font-weight: 600;
}

.price {
  font-weight: 700;
  color: $primary-color;
}

.stock-badge {
  display: inline-block;
  padding: 4px 12px;
  background: rgba(113, 197, 93, 0.1);
  color: $primary-color;
  border-radius: $border-radius;
  font-weight: 600;
  font-size: $font-size-small;

  &.out-of-stock {
    background: rgba(237, 60, 13, 0.1);
    color: $error-color;
  }

  &.low-stock {
    background: rgba(237, 137, 54, 0.1);
    color: $warning-color;
  }
}

.actions {
  display: flex;
  gap: $spacing-xs;
}

.btn-icon {
  background: none;
  border: none;
  padding: 8px;
  cursor: pointer;
  font-size: 1.2rem;
  border-radius: $border-radius;
  transition: background 0.2s ease;

  &:hover {
    background: $bg-light;
  }

  &.danger:hover {
    background: rgba(237, 60, 13, 0.1);
  }
}

.pagination {
  display: flex;
  justify-content: center;
  align-items: center;
  gap: $spacing-md;
  margin-top: $spacing-lg;

  .page-info {
    color: $text-light;
    font-weight: 600;
  }
}

.no-books {
  text-align: center;
  padding: $spacing-xl;
  color: $text-light;
}

// Modal Styles
.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
  padding: $spacing-md;
}

.modal {
  background: white;
  border-radius: $border-radius-lg;
  box-shadow: $shadow-lg;
  width: 100%;
  max-width: 600px;
  max-height: 90vh;
  overflow-y: auto;

  &.modal-small {
    max-width: 400px;
  }
}

.modal-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: $spacing-lg;
  border-bottom: 1px solid $border-color;

  h2 {
    font-size: 1.5rem;
    color: $text-color;
    margin: 0;
  }
}

.close-btn {
  background: none;
  border: none;
  font-size: 1.5rem;
  cursor: pointer;
  color: $text-light;
  padding: 0;
  width: 32px;
  height: 32px;
  border-radius: $border-radius;
  transition: all 0.2s ease;

  &:hover {
    background: $bg-light;
    color: $text-color;
  }
}

.modal-body {
  padding: $spacing-lg;

  .warning-text {
    color: $error-color;
    font-weight: 600;
    margin-top: $spacing-sm;
  }
}

.book-form {
  padding: $spacing-lg;
}

.form-row {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: $spacing-md;

  @media (max-width: $breakpoint-mobile) {
    grid-template-columns: 1fr;
  }
}

.form-actions {
  display: flex;
  justify-content: flex-end;
  gap: $spacing-sm;
  margin-top: $spacing-lg;
  padding-top: $spacing-lg;
  border-top: 1px solid $border-color;
}

.loading, .error-message {
  text-align: center;
  padding: $spacing-xl;
  font-size: $font-size-large;
}

.error-message {
  color: $error-color;
}

// Image Upload Styles
.image-preview-container {
  margin-bottom: $spacing-md;
  text-align: center;
}

.image-preview {
  max-width: 200px;
  max-height: 300px;
  object-fit: contain;
  border-radius: $border-radius;
  box-shadow: $shadow-sm;
  border: 2px solid $border-color;
}

.current-image-label {
  margin-top: $spacing-xs;
  font-size: $font-size-small;
  color: $text-light;
  font-weight: 600;
}

.file-input-wrapper {
  display: flex;
  align-items: center;
  gap: $spacing-sm;
  flex-wrap: wrap;
}

.file-input {
  display: none;
}

.file-input-label {
  display: inline-block;
  padding: 10px 20px;
  background: $bg-light;
  color: $text-color;
  border: 2px solid $border-color;
  border-radius: $border-radius;
  cursor: pointer;
  font-weight: 600;
  font-size: $font-size-base;
  transition: all 0.2s ease;

  &:hover {
    background: $primary-color;
    color: white;
    border-color: $primary-color;
  }
}

.file-name {
  font-size: $font-size-small;
  color: $text-light;
  max-width: 200px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.btn-clear-image {
  background: $error-color;
  color: white;
  border: none;
  border-radius: 50%;
  width: 28px;
  height: 28px;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  font-size: 1rem;
  font-weight: bold;
  transition: all 0.2s ease;

  &:hover {
    background: darken($error-color, 10%);
    transform: scale(1.1);
  }
}

.form-hint {
  margin-top: $spacing-xs;
  font-size: $font-size-small;
  color: $text-light;
  font-style: italic;
}
</style>
