<template>
  <div class="course-management">
    <AdminNav />
    <div class="container py-4">
      <div class="header">
        <h1>Course Management</h1>
        <button class="btn btn-primary" @click="showAddModal = true">
          ➕ Add New Course
        </button>
      </div>

      <!-- Filters -->
      <div class="filters">
        <input
          type="text"
          v-model="searchQuery"
          placeholder="Search courses..."
          class="form-input"
          @input="debouncedSearch"
        />
        <select v-model="categoryFilter" @change="fetchCourses" class="form-input">
          <option value="">All Categories</option>
          <option v-for="cat in categories" :key="cat" :value="cat">{{ cat }}</option>
        </select>
        <select v-model="levelFilter" @change="fetchCourses" class="form-input">
          <option value="">All Levels</option>
          <option value="beginner">Beginner</option>
          <option value="intermediate">Intermediate</option>
          <option value="advanced">Advanced</option>
        </select>
      </div>

      <!-- Courses Table -->
      <div v-if="loading" class="loading">Loading courses...</div>

      <div v-else-if="error" class="error-message">{{ error }}</div>

      <div v-else class="courses-table-container">
        <table class="courses-table">
          <thead>
            <tr>
              <th>Thumbnail</th>
              <th>Title</th>
              <th>Instructor</th>
              <th>Category</th>
              <th>Level</th>
              <th>Duration</th>
              <th>Price</th>
              <th>Status</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="course in courses" :key="course.id">
              <td>
                <img
                  v-if="course.thumbnail"
                  :src="`http://localhost:8000/uploads/${course.thumbnail}`"
                  :alt="course.title"
                  class="course-thumbnail"
                />
                <div v-else class="no-thumbnail">🎓</div>
              </td>
              <td class="course-title">{{ course.title }}</td>
              <td>{{ course.instructor }}</td>
              <td><span class="category-badge">{{ course.category }}</span></td>
              <td><span class="level-badge" :class="getLevelClass(course.level)">{{ course.level }}</span></td>
              <td>{{ course.duration_hours }}h</td>
              <td class="price">€{{ course.price.toFixed(2) }}</td>
              <td>
                <span
                  class="status-badge"
                  :class="{ 'status-published': course.is_published, 'status-draft': !course.is_published }"
                >
                  {{ course.is_published ? 'Published' : 'Draft' }}
                </span>
              </td>
              <td class="actions">
                <button
                  class="btn-icon"
                  @click="editCourse(course)"
                  title="Edit"
                >
                  ✏️
                </button>
                <button
                  class="btn-icon danger"
                  @click="confirmDelete(course)"
                  title="Delete"
                >
                  🗑️
                </button>
              </td>
            </tr>
          </tbody>
        </table>

        <div v-if="courses.length === 0" class="no-courses">
          No courses found. Add your first course!
        </div>
      </div>

      <!-- Pagination -->
      <div class="pagination" v-if="courses.length > 0">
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
          :disabled="courses.length < pageSize"
        >
          Next
        </button>
      </div>
    </div>

    <!-- Add/Edit Modal -->
    <div v-if="showAddModal || showEditModal" class="modal-overlay" @click="closeModal">
      <div class="modal modal-large" @click.stop>
        <div class="modal-header">
          <h2>{{ showEditModal ? 'Edit Course' : 'Add New Course' }}</h2>
          <button class="close-btn" @click="closeModal">✕</button>
        </div>

        <form @submit.prevent="saveCourse" class="course-form">
          <div class="form-group">
            <label class="form-label">Title *</label>
            <input
              type="text"
              v-model="courseForm.title"
              class="form-input"
              required
            />
          </div>

          <div class="form-group">
            <label class="form-label">Description *</label>
            <textarea
              v-model="courseForm.description"
              class="form-input"
              rows="4"
              required
            ></textarea>
          </div>

          <!-- Thumbnail Upload -->
          <div class="form-group">
            <label class="form-label">Thumbnail Image</label>
            
            <!-- Current Thumbnail Preview -->
            <div v-if="courseForm.thumbnail && !imagePreview" class="image-preview-container">
              <img
                :src="`http://localhost:8000/uploads/${courseForm.thumbnail}`"
                alt="Current thumbnail"
                class="image-preview"
              />
              <p class="current-image-label">Current Thumbnail</p>
            </div>

            <!-- New Image Preview -->
            <div v-if="imagePreview" class="image-preview-container">
              <img :src="imagePreview" alt="New thumbnail preview" class="image-preview" />
              <p class="current-image-label">New Thumbnail (Preview)</p>
            </div>

            <!-- File Input -->
            <div class="file-input-wrapper">
              <input
                type="file"
                ref="fileInput"
                @change="handleFileSelect"
                accept="image/*"
                class="file-input"
                id="thumbnailInput"
              />
              <label for="thumbnailInput" class="file-input-label">
                📁 Choose Image
              </label>
              <span v-if="selectedFile" class="file-name">{{ selectedFile.name }}</span>
              <button
                v-if="selectedFile || courseForm.thumbnail"
                type="button"
                class="btn-clear-image"
                @click="clearImage"
              >
                ✕
              </button>
            </div>
            <p class="form-hint">Recommended: 800x450px, PNG or JPG, max 5MB</p>
          </div>

          <div class="form-row">
            <div class="form-group">
              <label class="form-label">Instructor *</label>
              <input
                type="text"
                v-model="courseForm.instructor"
                class="form-input"
                required
              />
            </div>

            <div class="form-group">
              <label class="form-label">Category *</label>
              <input
                type="text"
                v-model="courseForm.category"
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
                v-model="courseForm.price"
                class="form-input"
                required
              />
            </div>

            <div class="form-group">
              <label class="form-label">Duration (hours) *</label>
              <input
                type="number"
                step="0.5"
                v-model="courseForm.duration_hours"
                class="form-input"
                required
              />
            </div>
          </div>

          <div class="form-row">
            <div class="form-group">
              <label class="form-label">Level *</label>
              <select v-model="courseForm.level" class="form-input" required>
                <option value="beginner">Beginner</option>
                <option value="intermediate">Intermediate</option>
                <option value="advanced">Advanced</option>
              </select>
            </div>

            <div class="form-group">
              <label class="form-label">Language</label>
              <input
                type="text"
                v-model="courseForm.language"
                class="form-input"
              />
            </div>
          </div>

          <div class="form-group">
            <label class="form-label">
              <input type="checkbox" v-model="courseForm.is_published" />
              Published (visible to users)
            </label>
          </div>

          <div class="form-actions">
            <button type="button" class="btn btn-outline" @click="closeModal">
              Cancel
            </button>
            <button type="submit" class="btn btn-primary" :disabled="saving || uploadingImage">
              {{ uploadingImage ? 'Uploading...' : saving ? 'Saving...' : 'Save Course' }}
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
          <p>Are you sure you want to delete "{{ courseToDelete?.title }}"?</p>
          <p class="warning-text">This action cannot be undone.</p>
        </div>
        <div class="form-actions">
          <button class="btn btn-outline" @click="showDeleteModal = false">
            Cancel
          </button>
          <button class="btn btn-primary" style="background-color: #ed3c0d" @click="deleteCourse">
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

const courses = ref([])
const categories = ref([])
const loading = ref(true)
const error = ref(null)
const searchQuery = ref('')
const categoryFilter = ref('')
const levelFilter = ref('')
const currentPage = ref(1)
const pageSize = 20

const showAddModal = ref(false)
const showEditModal = ref(false)
const showDeleteModal = ref(false)
const courseToDelete = ref(null)
const saving = ref(false)

// Image upload
const selectedFile = ref(null)
const imagePreview = ref(null)
const fileInput = ref(null)
const uploadingImage = ref(false)

const courseForm = ref({
  title: '',
  description: '',
  price: 0,
  instructor: '',
  category: '',
  duration_hours: 0,
  level: 'beginner',
  language: 'English',
  is_published: true,
  curriculum: []
})

let searchTimeout = null

const debouncedSearch = () => {
  clearTimeout(searchTimeout)
  searchTimeout = setTimeout(() => {
    fetchCourses()
  }, 500)
}

const fetchCourses = async () => {
  try {
    loading.value = true
    const params = {
      skip: (currentPage.value - 1) * pageSize,
      limit: pageSize
    }
    
    if (searchQuery.value) params.search = searchQuery.value
    if (categoryFilter.value) params.category = categoryFilter.value
    if (levelFilter.value) params.level = levelFilter.value

    const token = localStorage.getItem('access_token')
    const response = await axios.get('http://localhost:8000/api/courses/', {
      params,
      headers: { Authorization: `Bearer ${token}` }
    })
    courses.value = response.data
  } catch (err) {
    error.value = 'Failed to load courses'
    console.error('Fetch courses error:', err)
  } finally {
    loading.value = false
  }
}

const fetchCategories = async () => {
  try {
    const response = await axios.get('http://localhost:8000/api/courses/categories')
    categories.value = response.data.categories
  } catch (err) {
    console.error('Fetch categories error:', err)
  }
}

const getLevelClass = (level) => {
  const levelMap = {
    beginner: 'level-beginner',
    intermediate: 'level-intermediate',
    advanced: 'level-advanced'
  }
  return levelMap[level] || ''
}

const editCourse = (course) => {
  courseForm.value = { ...course }
  selectedFile.value = null
  imagePreview.value = null
  showEditModal.value = true
}

const confirmDelete = (course) => {
  courseToDelete.value = course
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
  // If editing, also clear the existing thumbnail
  if (showEditModal.value) {
    courseForm.value.thumbnail = null
  }
}

const uploadThumbnail = async (courseId) => {
  if (!selectedFile.value) return true
  
  try {
    uploadingImage.value = true
    const formData = new FormData()
    formData.append('file', selectedFile.value)
    
    const token = localStorage.getItem('access_token')
    await axios.post(
      `http://localhost:8000/api/courses/${courseId}/thumbnail`,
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
    console.error('Upload thumbnail error:', err)
    alert('Failed to upload thumbnail image')
    return false
  } finally {
    uploadingImage.value = false
  }
}

const deleteCourse = async () => {
  try {
    const token = localStorage.getItem('access_token')
    await axios.delete(`http://localhost:8000/api/courses/${courseToDelete.value.id}`, {
      headers: { Authorization: `Bearer ${token}` }
    })
    showDeleteModal.value = false
    courseToDelete.value = null
    await fetchCourses()
  } catch (err) {
    alert('Failed to delete course')
    console.error('Delete error:', err)
  }
}

const saveCourse = async () => {
  try {
    saving.value = true
    const token = localStorage.getItem('access_token')
    
    let courseId
    
    if (showEditModal.value) {
      // Update existing course
      await axios.put(
        `http://localhost:8000/api/courses/${courseForm.value.id}`,
        courseForm.value,
        { headers: { Authorization: `Bearer ${token}` } }
      )
      courseId = courseForm.value.id
    } else {
      // Create new course
      const response = await axios.post(
        'http://localhost:8000/api/courses/',
        courseForm.value,
        { headers: { Authorization: `Bearer ${token}` } }
      )
      courseId = response.data.id
    }
    
    // Upload thumbnail if selected
    if (selectedFile.value) {
      const uploadSuccess = await uploadThumbnail(courseId)
      if (!uploadSuccess) {
        alert('Course saved but image upload failed. You can try uploading the image again by editing the course.')
      }
    }
    
    closeModal()
    await fetchCourses()
  } catch (err) {
    alert('Failed to save course')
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
  courseForm.value = {
    title: '',
    description: '',
    price: 0,
    instructor: '',
    category: '',
    duration_hours: 0,
    level: 'beginner',
    language: 'English',
    is_published: true,
    curriculum: []
  }
}

const nextPage = () => {
  currentPage.value++
  fetchCourses()
}

const prevPage = () => {
  if (currentPage.value > 1) {
    currentPage.value--
    fetchCourses()
  }
}

onMounted(() => {
  fetchCourses()
  fetchCategories()
})
</script>

<style lang="scss" scoped>
@import '../../assets/styles/variables.scss';

.course-management {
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
  grid-template-columns: 2fr 1fr 1fr;
  gap: $spacing-md;
  margin-bottom: $spacing-lg;

  @media (max-width: $breakpoint-mobile) {
    grid-template-columns: 1fr;
  }
}

.courses-table-container {
  background: white;
  border-radius: $border-radius-lg;
  box-shadow: $shadow-sm;
  overflow-x: auto;
}

.courses-table {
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

.course-thumbnail {
  width: 80px;
  height: 45px;
  object-fit: cover;
  border-radius: $border-radius;
}

.no-thumbnail {
  width: 80px;
  height: 45px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: $bg-gray;
  border-radius: $border-radius;
  font-size: 1.5rem;
}

.course-title {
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

.level-badge {
  display: inline-block;
  padding: 4px 12px;
  border-radius: $border-radius-round;
  font-size: $font-size-small;
  font-weight: 600;
  text-transform: capitalize;

  &.level-beginner {
    background: rgba(72, 187, 120, 0.1);
    color: $success-color;
  }

  &.level-intermediate {
    background: rgba(237, 137, 54, 0.1);
    color: $warning-color;
  }

  &.level-advanced {
    background: rgba(237, 60, 13, 0.1);
    color: $error-color;
  }
}

.price {
  font-weight: 700;
  color: $primary-color;
}

.status-badge {
  display: inline-block;
  padding: 4px 12px;
  border-radius: $border-radius-round;
  font-size: $font-size-small;
  font-weight: 600;

  &.status-published {
    background: rgba(113, 197, 93, 0.1);
    color: $primary-color;
  }

  &.status-draft {
    background: rgba(156, 163, 175, 0.1);
    color: #6b7280;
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

.no-courses {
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

  &.modal-large {
    max-width: 800px;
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

.course-form {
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
  max-width: 300px;
  max-height: 200px;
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
