<template>
  <div class="course-catalog">
    <div class="container py-4">
      <h1 class="mb-3">Course Catalog</h1>

      <!-- Search and Filters -->
      <div class="filters-section card mb-3">
        <div class="search-bar mb-2">
          <input
            type="text"
            v-model="filters.search"
            @input="handleSearch"
            class="form-input"
            placeholder="Search by title, description, or instructor..."
          />
        </div>

        <div class="filter-grid">
          <div class="form-group">
            <label class="form-label">Category</label>
            <select v-model="filters.category" @change="applyFilters" class="form-input">
              <option value="">All Categories</option>
              <option v-for="cat in categories" :key="cat" :value="cat">{{ cat }}</option>
            </select>
          </div>

          <div class="form-group">
            <label class="form-label">Level</label>
            <select v-model="filters.level" @change="applyFilters" class="form-input">
              <option value="">All Levels</option>
              <option v-for="lvl in levels" :key="lvl" :value="lvl">{{ capitalize(lvl) }}</option>
            </select>
          </div>

          <div class="form-group">
            <label class="form-label">Min Price</label>
            <input
              type="number"
              v-model.number="filters.min_price"
              @change="applyFilters"
              class="form-input"
              placeholder="0"
              min="0"
            />
          </div>

          <div class="form-group">
            <label class="form-label">Max Price</label>
            <input
              type="number"
              v-model.number="filters.max_price"
              @change="applyFilters"
              class="form-input"
              placeholder="1000"
              min="0"
            />
          </div>

          <div class="form-group">
            <label class="form-label">Sort By</label>
            <select v-model="filters.sort_by" @change="applyFilters" class="form-input">
              <option value="created_at">Newest</option>
              <option value="title">Title</option>
              <option value="price">Price</option>
              <option value="rating_avg">Rating</option>
              <option value="duration_hours">Duration</option>
            </select>
          </div>

          <div class="form-group">
            <label class="form-label">Order</label>
            <select v-model="filters.sort_order" @change="applyFilters" class="form-input">
              <option value="asc">Ascending</option>
              <option value="desc">Descending</option>
            </select>
          </div>

          <div class="form-group flex-center">
            <button @click="resetFilters" class="btn btn-outline">
              Reset Filters
            </button>
          </div>
        </div>
      </div>

      <!-- Loading State -->
      <div v-if="loading" class="text-center py-4">
        <p>Loading courses...</p>
      </div>

      <!-- Error State -->
      <div v-else-if="error" class="text-center py-4">
        <p class="text-muted">{{ error }}</p>
      </div>

      <!-- Courses Grid -->
      <div v-else-if="courses.length > 0">
        <p class="text-muted mb-3">Showing {{ courses.length }} courses</p>
        <div class="grid grid-4">
          <CourseCard v-for="course in courses" :key="course.id" :course="course" />
        </div>
      </div>

      <!-- Empty State -->
      <div v-else class="text-center py-4">
        <p class="text-muted">No courses found. Try adjusting your filters.</p>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useCoursesStore } from '../stores/courses'
import CourseCard from '../components/CourseCard.vue'

const coursesStore = useCoursesStore()

const courses = ref([])
const categories = ref([])
const levels = ref(['beginner', 'intermediate', 'advanced'])
const loading = ref(true)
const error = ref(null)
let searchTimeout = null

const filters = reactive({
  search: '',
  category: '',
  level: '',
  min_price: null,
  max_price: null,
  sort_by: 'created_at',
  sort_order: 'desc',
})

const capitalize = (str) => str.charAt(0).toUpperCase() + str.slice(1)

const applyFilters = async () => {
  loading.value = true
  error.value = null

  try {
    const params = {
      skip: 0,
      limit: 50,
      sort_by: filters.sort_by,
      sort_order: filters.sort_order,
    }

    if (filters.search) params.search = filters.search
    if (filters.category) params.category = filters.category
    if (filters.level) params.level = filters.level
    if (filters.min_price !== null && filters.min_price !== '') params.min_price = filters.min_price
    if (filters.max_price !== null && filters.max_price !== '') params.max_price = filters.max_price

    const result = await coursesStore.fetchCourses(params)
    courses.value = result
  } catch (err) {
    error.value = 'Failed to load courses. Please try again.'
  } finally {
    loading.value = false
  }
}

const handleSearch = () => {
  // Debounce search
  if (searchTimeout) clearTimeout(searchTimeout)
  searchTimeout = setTimeout(() => {
    applyFilters()
  }, 500)
}

const resetFilters = () => {
  filters.search = ''
  filters.category = ''
  filters.level = ''
  filters.min_price = null
  filters.max_price = null
  filters.sort_by = 'created_at'
  filters.sort_order = 'desc'
  applyFilters()
}

onMounted(async () => {
  // Load categories
  categories.value = await coursesStore.fetchCategories()

  // Load levels
  levels.value = await coursesStore.fetchLevels()

  // Load courses
  await applyFilters()
})
</script>

<style lang="scss" scoped>
@import '../assets/styles/variables.scss';

.filters-section {
  padding: $spacing-md;
}

.search-bar {
  input {
    width: 100%;
  }
}

.filter-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
  gap: $spacing-md;

  @media (max-width: $breakpoint-mobile) {
    grid-template-columns: 1fr;
  }
}
</style>
