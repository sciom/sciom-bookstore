<template>
  <div class="user-management">
    <AdminNav />
    <div class="container py-4">
      <div class="header">
        <h1>User Management</h1>
        <div class="stats-summary">
          <div class="stat-badge">
            <span class="stat-value">{{ users.length }}</span>
            <span class="stat-label">Total Users</span>
          </div>
          <div class="stat-badge admin">
            <span class="stat-value">{{ adminCount }}</span>
            <span class="stat-label">Admins</span>
          </div>
          <div class="stat-badge user">
            <span class="stat-value">{{ regularUserCount }}</span>
            <span class="stat-label">Regular Users</span>
          </div>
        </div>
      </div>

      <!-- Filters -->
      <div class="filters">
        <input
          type="text"
          v-model="searchQuery"
          placeholder="Search by name or email..."
          class="form-input"
          @input="debouncedSearch"
        />
        <select v-model="roleFilter" @change="fetchUsers" class="form-input">
          <option value="">All Roles</option>
          <option value="user">User</option>
          <option value="admin">Admin</option>
        </select>
      </div>

      <!-- Users Table -->
      <div v-if="loading" class="loading">Loading users...</div>

      <div v-else-if="error" class="error-message">{{ error }}</div>

      <div v-else class="users-table-container">
        <table class="users-table">
          <thead>
            <tr>
              <th>Name</th>
              <th>Email</th>
              <th>Role</th>
              <th>Registered</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="user in filteredUsers" :key="user.id">
              <td class="user-name">
                {{ user.first_name }} {{ user.last_name }}
              </td>
              <td class="user-email">{{ user.email }}</td>
              <td>
                <span
                  class="role-badge"
                  :class="getRoleClass(user.role)"
                >
                  {{ user.role }}
                </span>
              </td>
              <td class="date">{{ formatDate(user.created_at) }}</td>
              <td class="actions">
                <button
                  class="btn-icon"
                  @click="viewUser(user)"
                  title="View Details"
                >
                  👁️
                </button>
                <button
                  class="btn-icon"
                  @click="editUserRole(user)"
                  title="Change Role"
                >
                  ⚙️
                </button>
                <button
                  class="btn-icon danger"
                  @click="confirmDelete(user)"
                  title="Delete"
                  :disabled="user.id === currentUserId"
                >
                  🗑️
                </button>
              </td>
            </tr>
          </tbody>
        </table>

        <div v-if="filteredUsers.length === 0" class="no-users">
          No users found.
        </div>
      </div>

      <!-- Pagination -->
      <div class="pagination" v-if="users.length > 0">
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
          :disabled="users.length < pageSize"
        >
          Next
        </button>
      </div>
    </div>

    <!-- User Details Modal -->
    <div v-if="showDetailsModal" class="modal-overlay" @click="closeDetailsModal">
      <div class="modal" @click.stop>
        <div class="modal-header">
          <h2>User Details</h2>
          <button class="close-btn" @click="closeDetailsModal">✕</button>
        </div>

        <div class="modal-body" v-if="selectedUser">
          <div class="detail-section">
            <h3>Personal Information</h3>
            <div class="detail-row">
              <span class="label">Name:</span>
              <span class="value">{{ selectedUser.first_name }} {{ selectedUser.last_name }}</span>
            </div>
            <div class="detail-row">
              <span class="label">Email:</span>
              <span class="value">{{ selectedUser.email }}</span>
            </div>
            <div class="detail-row">
              <span class="label">Role:</span>
              <span class="value">
                <span
                  class="role-badge"
                  :class="getRoleClass(selectedUser.role)"
                >
                  {{ selectedUser.role }}
                </span>
              </span>
            </div>
            <div class="detail-row">
              <span class="label">Registered:</span>
              <span class="value">{{ formatDate(selectedUser.created_at) }}</span>
            </div>
          </div>

          <div class="detail-section" v-if="selectedUser.address">
            <h3>Address</h3>
            <div class="address">
              <p>{{ selectedUser.address.street }}</p>
              <p>{{ selectedUser.address.city }}, {{ selectedUser.address.postal_code }}</p>
              <p>{{ selectedUser.address.country }}</p>
              <p v-if="selectedUser.address.phone">Phone: {{ selectedUser.address.phone }}</p>
            </div>
          </div>

          <div class="detail-section" v-else>
            <h3>Address</h3>
            <p class="no-data">No address information available</p>
          </div>
        </div>

        <div class="form-actions">
          <button class="btn btn-outline" @click="closeDetailsModal">
            Close
          </button>
          <button class="btn btn-primary" @click="editUserRoleFromDetails">
            Change Role
          </button>
        </div>
      </div>
    </div>

    <!-- Edit Role Modal -->
    <div v-if="showEditModal" class="modal-overlay" @click="closeEditModal">
      <div class="modal modal-small" @click.stop>
        <div class="modal-header">
          <h2>Change User Role</h2>
          <button class="close-btn" @click="closeEditModal">✕</button>
        </div>

        <form @submit.prevent="saveUserRole" class="user-form">
          <div class="form-group">
            <label class="form-label">User</label>
            <input
              type="text"
              :value="selectedUser ? `${selectedUser.first_name} ${selectedUser.last_name} (${selectedUser.email})` : ''"
              class="form-input"
              disabled
            />
          </div>

          <div class="form-group">
            <label class="form-label">Role *</label>
            <select v-model="roleForm.role" class="form-input" required>
              <option value="user">User</option>
              <option value="admin">Admin</option>
            </select>
            <p class="form-hint">
              <strong>Admin:</strong> Full access to admin panel and all features<br>
              <strong>User:</strong> Regular customer with access to shopping features only
            </p>
          </div>

          <div class="form-actions">
            <button type="button" class="btn btn-outline" @click="closeEditModal">
              Cancel
            </button>
            <button type="submit" class="btn btn-primary" :disabled="saving">
              {{ saving ? 'Saving...' : 'Update Role' }}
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
          <p>Are you sure you want to delete user <strong>{{ userToDelete?.first_name }} {{ userToDelete?.last_name }}</strong>?</p>
          <p class="warning-text">This action cannot be undone. All user data, orders, and reviews will be permanently deleted.</p>
        </div>
        <div class="form-actions">
          <button class="btn btn-outline" @click="showDeleteModal = false">
            Cancel
          </button>
          <button class="btn btn-primary" style="background-color: #ed3c0d" @click="deleteUser">
            Delete User
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import axios from 'axios'
import AdminNav from '../../components/AdminNav.vue'

const users = ref([])
const loading = ref(true)
const error = ref(null)
const searchQuery = ref('')
const roleFilter = ref('')
const currentPage = ref(1)
const pageSize = 100
const currentUserId = ref(null)

const showDetailsModal = ref(false)
const showEditModal = ref(false)
const showDeleteModal = ref(false)
const selectedUser = ref(null)
const userToDelete = ref(null)
const saving = ref(false)

const roleForm = ref({
  role: ''
})

let searchTimeout = null

const filteredUsers = computed(() => {
  if (!searchQuery.value) return users.value
  
  const query = searchQuery.value.toLowerCase()
  return users.value.filter(user => {
    const matchName = `${user.first_name} ${user.last_name}`.toLowerCase().includes(query)
    const matchEmail = user.email.toLowerCase().includes(query)
    return matchName || matchEmail
  })
})

const adminCount = computed(() => {
  return users.value.filter(u => u.role === 'admin').length
})

const regularUserCount = computed(() => {
  return users.value.filter(u => u.role === 'user').length
})

const debouncedSearch = () => {
  clearTimeout(searchTimeout)
  searchTimeout = setTimeout(() => {
    // Search is done client-side in filteredUsers
  }, 300)
}

const fetchUsers = async () => {
  try {
    loading.value = true
    const params = {
      skip: (currentPage.value - 1) * pageSize,
      limit: pageSize
    }
    
    if (roleFilter.value) params.role = roleFilter.value

    const token = localStorage.getItem('access_token')
    const response = await axios.get('http://localhost:8000/api/users/', {
      params,
      headers: { Authorization: `Bearer ${token}` }
    })
    users.value = response.data
  } catch (err) {
    error.value = 'Failed to load users'
    console.error('Fetch users error:', err)
  } finally {
    loading.value = false
  }
}

const fetchCurrentUser = async () => {
  try {
    const token = localStorage.getItem('access_token')
    const response = await axios.get('http://localhost:8000/api/users/me', {
      headers: { Authorization: `Bearer ${token}` }
    })
    currentUserId.value = response.data.id
  } catch (err) {
    console.error('Fetch current user error:', err)
  }
}

const getRoleClass = (role) => {
  return role === 'admin' ? 'role-admin' : 'role-user'
}

const formatDate = (dateString) => {
  if (!dateString) return 'N/A'
  const date = new Date(dateString)
  return date.toLocaleDateString('en-GB', {
    year: 'numeric',
    month: 'short',
    day: 'numeric'
  })
}

const viewUser = (user) => {
  selectedUser.value = user
  showDetailsModal.value = true
}

const editUserRole = (user) => {
  selectedUser.value = user
  roleForm.value = {
    role: user.role
  }
  showEditModal.value = true
}

const editUserRoleFromDetails = () => {
  showDetailsModal.value = false
  roleForm.value = {
    role: selectedUser.value.role
  }
  showEditModal.value = true
}

const saveUserRole = async () => {
  try {
    saving.value = true
    const token = localStorage.getItem('access_token')
    
    await axios.patch(
      `http://localhost:8000/api/users/${selectedUser.value.id}/role`,
      null,
      {
        params: { role: roleForm.value.role },
        headers: { Authorization: `Bearer ${token}` }
      }
    )
    
    closeEditModal()
    await fetchUsers()
  } catch (err) {
    alert('Failed to update user role')
    console.error('Update error:', err)
  } finally {
    saving.value = false
  }
}

const confirmDelete = (user) => {
  if (user.id === currentUserId.value) {
    alert('You cannot delete your own account')
    return
  }
  userToDelete.value = user
  showDeleteModal.value = true
}

const deleteUser = async () => {
  try {
    const token = localStorage.getItem('access_token')
    await axios.delete(`http://localhost:8000/api/users/${userToDelete.value.id}`, {
      headers: { Authorization: `Bearer ${token}` }
    })
    showDeleteModal.value = false
    userToDelete.value = null
    await fetchUsers()
  } catch (err) {
    alert('Failed to delete user')
    console.error('Delete error:', err)
  }
}

const closeDetailsModal = () => {
  showDetailsModal.value = false
  selectedUser.value = null
}

const closeEditModal = () => {
  showEditModal.value = false
  selectedUser.value = null
  roleForm.value = {
    role: ''
  }
}

const nextPage = () => {
  currentPage.value++
  fetchUsers()
}

const prevPage = () => {
  if (currentPage.value > 1) {
    currentPage.value--
    fetchUsers()
  }
}

onMounted(() => {
  fetchUsers()
  fetchCurrentUser()
})
</script>

<style lang="scss" scoped>
@import '../../assets/styles/variables.scss';

.user-management {
  min-height: calc(100vh - 200px);
  background-color: $bg-light;
}

.header {
  margin-bottom: $spacing-lg;

  h1 {
    font-size: 2rem;
    color: $text-color;
    margin-bottom: $spacing-md;
  }
}

.stats-summary {
  display: flex;
  gap: $spacing-md;
  flex-wrap: wrap;
}

.stat-badge {
  background: white;
  border-radius: $border-radius;
  padding: $spacing-md $spacing-lg;
  display: flex;
  flex-direction: column;
  align-items: center;
  box-shadow: $shadow-sm;
  border-left: 4px solid $primary-color;

  &.admin {
    border-left-color: $error-color;
  }

  &.user {
    border-left-color: #4299e1;
  }

  .stat-value {
    font-size: 1.8rem;
    font-weight: 700;
    color: $text-color;
  }

  .stat-label {
    font-size: $font-size-small;
    color: $text-light;
    text-transform: uppercase;
    letter-spacing: 1px;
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

.users-table-container {
  background: white;
  border-radius: $border-radius-lg;
  box-shadow: $shadow-sm;
  overflow-x: auto;
}

.users-table {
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

.user-name {
  font-weight: 600;
}

.user-email {
  color: $text-light;
  font-size: $font-size-small;
}

.role-badge {
  display: inline-block;
  padding: 4px 12px;
  border-radius: $border-radius-round;
  font-size: $font-size-small;
  font-weight: 600;
  text-transform: capitalize;

  &.role-admin {
    background: rgba(237, 60, 13, 0.1);
    color: $error-color;
  }

  &.role-user {
    background: rgba(66, 153, 225, 0.1);
    color: #4299e1;
  }
}

.date {
  font-size: $font-size-small;
  color: $text-light;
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

  &:hover:not(:disabled) {
    background: $bg-light;
  }

  &.danger:hover:not(:disabled) {
    background: rgba(237, 60, 13, 0.1);
  }

  &:disabled {
    opacity: 0.3;
    cursor: not-allowed;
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

.no-users {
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
    max-width: 500px;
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
    font-size: $font-size-small;
  }
}

.detail-section {
  margin-bottom: $spacing-lg;

  h3 {
    font-size: 1.1rem;
    color: $text-color;
    margin-bottom: $spacing-md;
    padding-bottom: $spacing-sm;
    border-bottom: 2px solid $primary-color;
  }
}

.detail-row {
  display: flex;
  justify-content: space-between;
  padding: $spacing-sm 0;
  border-bottom: 1px solid $border-color;

  .label {
    font-weight: 600;
    color: $text-light;
  }

  .value {
    color: $text-color;
  }
}

.address {
  p {
    margin: $spacing-xs 0;
    color: $text-color;
  }
}

.no-data {
  color: $text-light;
  font-style: italic;
}

.user-form {
  padding: $spacing-lg;
}

.form-hint {
  margin-top: $spacing-xs;
  font-size: $font-size-small;
  color: $text-light;
  line-height: 1.6;
}

.form-actions {
  display: flex;
  justify-content: flex-end;
  gap: $spacing-sm;
  margin-top: $spacing-lg;
  padding: $spacing-lg;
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
</style>
