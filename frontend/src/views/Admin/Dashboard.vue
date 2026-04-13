<template>
  <div class="admin-dashboard">
    <AdminNav />
    <div class="container py-4">
      <div class="dashboard-header">
        <h1>Admin Dashboard</h1>
        <p class="subtitle">Welcome back! Here's what's happening with your store.</p>
      </div>

      <div v-if="loading" class="loading">
        <p>Loading dashboard...</p>
      </div>

      <div v-else-if="error" class="error-message">
        <p>{{ error }}</p>
      </div>

      <div v-else>
        <!-- Statistics Cards -->
        <div class="stats-grid">
          <div class="stat-card">
            <div class="stat-icon books">📚</div>
            <div class="stat-content">
              <h3>{{ stats.total_books }}</h3>
              <p>Total Books</p>
            </div>
          </div>

          <div class="stat-card">
            <div class="stat-icon users">👥</div>
            <div class="stat-content">
              <h3>{{ stats.total_users }}</h3>
              <p>Total Users</p>
              <span class="badge">+{{ stats.new_users }} this week</span>
            </div>
          </div>

          <div class="stat-card">
            <div class="stat-icon orders">📦</div>
            <div class="stat-content">
              <h3>{{ stats.total_orders }}</h3>
              <p>Total Orders</p>
              <span class="badge">{{ stats.recent_orders }} last 30 days</span>
            </div>
          </div>

          <div class="stat-card">
            <div class="stat-icon revenue">💰</div>
            <div class="stat-content">
              <h3>€{{ stats.total_revenue.toFixed(2) }}</h3>
              <p>Total Revenue</p>
              <span class="badge">€{{ stats.recent_revenue.toFixed(2) }} this month</span>
            </div>
          </div>

          <div class="stat-card">
            <div class="stat-icon courses">🎓</div>
            <div class="stat-content">
              <h3>{{ stats.total_courses }}</h3>
              <p>Total Courses</p>
            </div>
          </div>

          <div class="stat-card warning">
            <div class="stat-icon stock">⚠️</div>
            <div class="stat-content">
              <h3>{{ stats.low_stock_books }}</h3>
              <p>Low Stock Items</p>
              <span class="badge">{{ stats.out_of_stock }} out of stock</span>
            </div>
          </div>

          <div class="stat-card highlight">
            <div class="stat-icon pending">⏳</div>
            <div class="stat-content">
              <h3>{{ stats.pending_orders }}</h3>
              <p>Pending Orders</p>
            </div>
          </div>
        </div>

        <!-- Top Selling Books -->
        <div class="section top-books" v-if="stats.top_books && stats.top_books.length > 0">
          <h2>Top Selling Books</h2>
          <div class="top-books-list">
            <div v-for="book in stats.top_books" :key="book.id" class="top-book-item">
              <div class="book-info">
                <h4>{{ book.title }}</h4>
                <p>by {{ book.author }}</p>
              </div>
              <div class="book-sales">
                <span class="sales-count">{{ book.total_sold }} sold</span>
              </div>
            </div>
          </div>
        </div>

        <!-- Quick Actions -->
        <div class="section quick-actions">
          <h2>Quick Actions</h2>
          <div class="actions-grid">
            <router-link to="/admin/books" class="action-card">
              <span class="action-icon">📚</span>
              <h3>Manage Books</h3>
              <p>Add, edit, or remove books</p>
            </router-link>

            <router-link to="/admin/orders" class="action-card">
              <span class="action-icon">📦</span>
              <h3>View Orders</h3>
              <p>Process and manage orders</p>
            </router-link>

            <router-link to="/admin/users" class="action-card">
              <span class="action-icon">👥</span>
              <h3>Manage Users</h3>
              <p>View and manage user accounts</p>
            </router-link>

            <router-link to="/admin/courses" class="action-card">
              <span class="action-icon">🎓</span>
              <h3>Manage Courses</h3>
              <p>Add and manage courses</p>
            </router-link>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import axios from 'axios'
import AdminNav from '../../components/AdminNav.vue'

const stats = ref({
  total_users: 0,
  total_books: 0,
  total_courses: 0,
  total_orders: 0,
  recent_orders: 0,
  total_revenue: 0,
  recent_revenue: 0,
  low_stock_books: 0,
  out_of_stock: 0,
  new_users: 0,
  pending_orders: 0,
  top_books: []
})
const loading = ref(true)
const error = ref(null)

onMounted(async () => {
  try {
    const token = localStorage.getItem('access_token')
    const response = await axios.get('http://localhost:8000/api/admin/stats', {
      headers: { Authorization: `Bearer ${token}` }
    })
    stats.value = response.data
  } catch (err) {
    error.value = 'Failed to load dashboard statistics'
    console.error('Dashboard error:', err)
  } finally {
    loading.value = false
  }
})
</script>

<style lang="scss" scoped>
@import '../../assets/styles/variables.scss';

.admin-dashboard {
  min-height: calc(100vh - 200px);
  background-color: $bg-light;
}

.dashboard-header {
  margin-bottom: $spacing-xl;

  h1 {
    font-size: 2.5rem;
    color: $text-color;
    margin-bottom: $spacing-xs;
  }

  .subtitle {
    color: $text-light;
    font-size: $font-size-large;
  }
}

.loading, .error-message {
  text-align: center;
  padding: $spacing-xl;
  font-size: $font-size-large;
}

.error-message {
  color: $error-color;
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
  gap: $spacing-md;
  margin-bottom: $spacing-xl;
}

.stat-card {
  background: white;
  border-radius: $border-radius-lg;
  padding: $spacing-md;
  box-shadow: $shadow-sm;
  display: flex;
  align-items: center;
  gap: $spacing-md;
  transition: transform 0.3s ease, box-shadow 0.3s ease;

  &:hover {
    transform: translateY(-4px);
    box-shadow: $shadow-md;
  }

  &.warning {
    border-left: 4px solid $warning-color;
  }

  &.highlight {
    border-left: 4px solid $primary-color;
  }
}

.stat-icon {
  font-size: 2.5rem;
  width: 60px;
  height: 60px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 12px;
  background: $bg-light;

  &.books { background: rgba(113, 197, 93, 0.1); }
  &.users { background: rgba(56, 142, 60, 0.1); }
  &.orders { background: rgba(237, 137, 54, 0.1); }
  &.revenue { background: rgba(113, 197, 93, 0.2); }
  &.courses { background: rgba(56, 142, 60, 0.15); }
  &.stock { background: rgba(237, 137, 54, 0.1); }
  &.pending { background: rgba(113, 197, 93, 0.15); }
}

.stat-content {
  flex: 1;

  h3 {
    font-size: 2rem;
    font-weight: 700;
    color: $text-color;
    margin-bottom: $spacing-xs;
    line-height: 1;
  }

  p {
    color: $text-light;
    font-size: $font-size-base;
    margin: 0;
  }

  .badge {
    display: inline-block;
    margin-top: $spacing-xs;
    padding: 4px 8px;
    background: $bg-light;
    color: $primary-color;
    font-size: $font-size-small;
    border-radius: $border-radius;
    font-weight: 600;
  }
}

.section {
  background: white;
  border-radius: $border-radius-lg;
  padding: $spacing-lg;
  box-shadow: $shadow-sm;
  margin-bottom: $spacing-lg;

  h2 {
    font-size: 1.5rem;
    color: $text-color;
    margin-bottom: $spacing-md;
    padding-bottom: $spacing-sm;
    border-bottom: 2px solid $bg-light;
  }
}

.top-books-list {
  display: flex;
  flex-direction: column;
  gap: $spacing-sm;
}

.top-book-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: $spacing-sm $spacing-md;
  background: $bg-light;
  border-radius: $border-radius;
  transition: background 0.3s ease;

  &:hover {
    background: darken($bg-light, 3%);
  }

  .book-info {
    h4 {
      font-size: $font-size-large;
      color: $text-color;
      margin-bottom: 4px;
      font-weight: 600;
    }

    p {
      font-size: $font-size-small;
      color: $text-light;
      margin: 0;
    }
  }

  .sales-count {
    font-size: $font-size-base;
    font-weight: 700;
    color: $primary-color;
    background: white;
    padding: 6px 12px;
    border-radius: $border-radius;
  }
}

.actions-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
  gap: $spacing-md;
}

.action-card {
  background: $bg-light;
  border-radius: $border-radius-lg;
  padding: $spacing-lg;
  text-align: center;
  transition: all 0.3s ease;
  text-decoration: none;
  border: 2px solid transparent;

  &:hover {
    background: white;
    border-color: $primary-color;
    transform: translateY(-4px);
    box-shadow: $shadow-md;
  }

  .action-icon {
    font-size: 3rem;
    display: block;
    margin-bottom: $spacing-sm;
  }

  h3 {
    font-size: 1.1rem;
    color: $text-color;
    margin-bottom: $spacing-xs;
    font-weight: 600;
  }

  p {
    font-size: $font-size-small;
    color: $text-light;
    margin: 0;
  }
}

@media (max-width: $breakpoint-mobile) {
  .stats-grid {
    grid-template-columns: 1fr;
  }

  .actions-grid {
    grid-template-columns: 1fr;
  }
}
</style>
