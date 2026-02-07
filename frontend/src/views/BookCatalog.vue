<template>
  <div class="book-catalog">
    <div class="container py-4">
      <h1 class="mb-3">Book Catalog</h1>

      <!-- Search and Filters -->
      <div class="filters-section card mb-3">
        <div class="search-bar mb-2">
          <input
            type="text"
            v-model="filters.search"
            @input="handleSearch"
            class="form-input"
            placeholder="Search by title, author, or ISBN..."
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
            <label class="form-label">Min Price (€)</label>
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
            <label class="form-label">Max Price (€)</label>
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
        <p>Loading books...</p>
      </div>

      <!-- Error State -->
      <div v-else-if="error" class="text-center py-4">
        <p class="text-muted">{{ error }}</p>
      </div>

      <!-- Books Grid -->
      <div v-else-if="books.length > 0">
        <p class="text-muted mb-3">Showing {{ books.length }} books</p>
        <div class="grid grid-4">
          <BookCard v-for="book in books" :key="book.id" :book="book" />
        </div>
      </div>

      <!-- Empty State -->
      <div v-else class="text-center py-4">
        <p class="text-muted">No books found. Try adjusting your filters.</p>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useBooksStore } from '../stores/books'
import BookCard from '../components/BookCard.vue'

const booksStore = useBooksStore()

const books = ref([])
const categories = ref([])
const loading = ref(true)
const error = ref(null)
let searchTimeout = null

const filters = reactive({
  search: '',
  category: '',
  min_price: null,
  max_price: null,
  sort_by: 'created_at',
  sort_order: 'desc',
})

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
    if (filters.min_price !== null && filters.min_price !== '') params.min_price = filters.min_price
    if (filters.max_price !== null && filters.max_price !== '') params.max_price = filters.max_price

    const result = await booksStore.fetchBooks(params)
    books.value = result
  } catch (err) {
    error.value = 'Failed to load books. Please try again.'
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
  filters.min_price = null
  filters.max_price = null
  filters.sort_by = 'created_at'
  filters.sort_order = 'desc'
  applyFilters()
}

onMounted(async () => {
  // Load categories
  categories.value = await booksStore.fetchCategories()
  
  // Load books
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
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: $spacing-md;

  @media (max-width: $breakpoint-mobile) {
    grid-template-columns: 1fr;
  }
}
</style>
