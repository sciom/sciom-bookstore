<template>
  <div class="order-management">
    <AdminNav />
    <div class="container py-4">
      <div class="header">
        <h1>Order Management</h1>
        <div class="stats-summary">
          <div class="stat-badge">
            <span class="stat-value">{{ orders.length }}</span>
            <span class="stat-label">Total Orders</span>
          </div>
          <div class="stat-badge pending">
            <span class="stat-value">{{ pendingCount }}</span>
            <span class="stat-label">Pending</span>
          </div>
          <div class="stat-badge shipped">
            <span class="stat-value">{{ shippedCount }}</span>
            <span class="stat-label">Shipped</span>
          </div>
        </div>
      </div>

      <!-- Filters -->
      <div class="filters">
        <input
          type="text"
          v-model="searchQuery"
          placeholder="Search by order number, user email..."
          class="form-input"
          @input="debouncedSearch"
        />
        <select v-model="statusFilter" @change="fetchOrders" class="form-input">
          <option value="">All Statuses</option>
          <option value="pending">Pending</option>
          <option value="paid">Paid</option>
          <option value="processing">Processing</option>
          <option value="shipped">Shipped</option>
          <option value="delivered">Delivered</option>
          <option value="cancelled">Cancelled</option>
        </select>
      </div>

      <!-- Orders Table -->
      <div v-if="loading" class="loading">Loading orders...</div>

      <div v-else-if="error" class="error-message">{{ error }}</div>

      <div v-else class="orders-table-container">
        <table class="orders-table">
          <thead>
            <tr>
              <th>Order #</th>
              <th>Customer</th>
              <th>Items</th>
              <th>Total</th>
              <th>Status</th>
              <th>Payment</th>
              <th>Date</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="order in filteredOrders" :key="order.id">
              <td class="order-number">{{ order.order_number }}</td>
              <td>
                <div class="customer-info">
                  <div class="customer-name">
                    {{ order.shipping_address.first_name }} {{ order.shipping_address.last_name }}
                  </div>
                  <div class="customer-email">{{ getUserEmail(order.user_id) }}</div>
                </div>
              </td>
              <td>
                <span class="items-count">{{ order.items.length }} item(s)</span>
              </td>
              <td class="total">€{{ order.total.toFixed(2) }}</td>
              <td>
                <span
                  class="status-badge"
                  :class="getStatusClass(order.status)"
                >
                  {{ order.status }}
                </span>
              </td>
              <td>
                <span class="payment-method">{{ order.payment_method }}</span>
              </td>
              <td class="date">{{ formatDate(order.created_at) }}</td>
              <td class="actions">
                <button
                  class="btn-icon"
                  @click="viewOrder(order)"
                  title="View Details"
                >
                  👁️
                </button>
                <button
                  class="btn-icon"
                  @click="editOrder(order)"
                  title="Edit Status"
                >
                  ✏️
                </button>
              </td>
            </tr>
          </tbody>
        </table>

        <div v-if="filteredOrders.length === 0" class="no-orders">
          No orders found.
        </div>
      </div>

      <!-- Pagination -->
      <div class="pagination" v-if="orders.length > 0">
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
          :disabled="orders.length < pageSize"
        >
          Next
        </button>
      </div>
    </div>

    <!-- Order Details Modal -->
    <div v-if="showDetailsModal" class="modal-overlay" @click="closeDetailsModal">
      <div class="modal modal-large" @click.stop>
        <div class="modal-header">
          <h2>Order Details - {{ selectedOrder?.order_number }}</h2>
          <button class="close-btn" @click="closeDetailsModal">✕</button>
        </div>

        <div class="modal-body" v-if="selectedOrder">
          <!-- Order Info -->
          <div class="order-details-grid">
            <div class="detail-section">
              <h3>Order Information</h3>
              <div class="detail-row">
                <span class="label">Order Number:</span>
                <span class="value">{{ selectedOrder.order_number }}</span>
              </div>
              <div class="detail-row">
                <span class="label">Status:</span>
                <span
                  class="value status-badge"
                  :class="getStatusClass(selectedOrder.status)"
                >
                  {{ selectedOrder.status }}
                </span>
              </div>
              <div class="detail-row">
                <span class="label">Payment Method:</span>
                <span class="value">{{ selectedOrder.payment_method }}</span>
              </div>
              <div class="detail-row" v-if="selectedOrder.tracking_number">
                <span class="label">Tracking #:</span>
                <span class="value">{{ selectedOrder.tracking_number }}</span>
              </div>
              <div class="detail-row">
                <span class="label">Order Date:</span>
                <span class="value">{{ formatDate(selectedOrder.created_at) }}</span>
              </div>
            </div>

            <div class="detail-section">
              <h3>Shipping Address</h3>
              <div class="address">
                <p>{{ selectedOrder.shipping_address.first_name }} {{ selectedOrder.shipping_address.last_name }}</p>
                <p>{{ selectedOrder.shipping_address.street }}</p>
                <p>{{ selectedOrder.shipping_address.city }}, {{ selectedOrder.shipping_address.postal_code }}</p>
                <p>{{ selectedOrder.shipping_address.country }}</p>
                <p v-if="selectedOrder.shipping_address.phone">Phone: {{ selectedOrder.shipping_address.phone }}</p>
              </div>
            </div>
          </div>

          <!-- Order Items -->
          <div class="detail-section">
            <h3>Order Items</h3>
            <table class="items-table">
              <thead>
                <tr>
                  <th>Book Title</th>
                  <th>Price</th>
                  <th>Quantity</th>
                  <th>Subtotal</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="item in selectedOrder.items" :key="item.book_id">
                  <td>{{ item.title }}</td>
                  <td>€{{ item.price.toFixed(2) }}</td>
                  <td>{{ item.quantity }}</td>
                  <td>€{{ (item.price * item.quantity).toFixed(2) }}</td>
                </tr>
              </tbody>
            </table>

            <div class="order-totals">
              <div class="total-row">
                <span>Subtotal:</span>
                <span>€{{ selectedOrder.subtotal.toFixed(2) }}</span>
              </div>
              <div class="total-row">
                <span>Tax:</span>
                <span>€{{ selectedOrder.tax.toFixed(2) }}</span>
              </div>
              <div class="total-row">
                <span>Shipping:</span>
                <span>€{{ selectedOrder.shipping.toFixed(2) }}</span>
              </div>
              <div class="total-row grand-total">
                <span>Total:</span>
                <span>€{{ selectedOrder.total.toFixed(2) }}</span>
              </div>
            </div>
          </div>
        </div>

        <div class="form-actions">
          <button class="btn btn-outline" @click="closeDetailsModal">
            Close
          </button>
          <button class="btn btn-primary" @click="editOrderFromDetails">
            Update Status
          </button>
        </div>
      </div>
    </div>

    <!-- Edit Order Status Modal -->
    <div v-if="showEditModal" class="modal-overlay" @click="closeEditModal">
      <div class="modal" @click.stop>
        <div class="modal-header">
          <h2>Update Order Status</h2>
          <button class="close-btn" @click="closeEditModal">✕</button>
        </div>

        <form @submit.prevent="saveOrderStatus" class="order-form">
          <div class="form-group">
            <label class="form-label">Order Number</label>
            <input
              type="text"
              :value="selectedOrder?.order_number"
              class="form-input"
              disabled
            />
          </div>

          <div class="form-group">
            <label class="form-label">Status *</label>
            <select v-model="statusForm.status" class="form-input" required>
              <option value="pending">Pending</option>
              <option value="paid">Paid</option>
              <option value="processing">Processing</option>
              <option value="shipped">Shipped</option>
              <option value="delivered">Delivered</option>
              <option value="cancelled">Cancelled</option>
            </select>
          </div>

          <div class="form-group" v-if="statusForm.status === 'shipped'">
            <label class="form-label">Tracking Number</label>
            <input
              type="text"
              v-model="statusForm.tracking_number"
              class="form-input"
              placeholder="Enter tracking number"
            />
          </div>

          <div class="form-actions">
            <button type="button" class="btn btn-outline" @click="closeEditModal">
              Cancel
            </button>
            <button type="submit" class="btn btn-primary" :disabled="saving">
              {{ saving ? 'Saving...' : 'Update Status' }}
            </button>
          </div>
        </form>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import axios from 'axios'
import AdminNav from '../../components/AdminNav.vue'

const orders = ref([])
const users = ref([])
const loading = ref(true)
const error = ref(null)
const searchQuery = ref('')
const statusFilter = ref('')
const currentPage = ref(1)
const pageSize = 20

const showDetailsModal = ref(false)
const showEditModal = ref(false)
const selectedOrder = ref(null)
const saving = ref(false)

const statusForm = ref({
  status: '',
  tracking_number: ''
})

let searchTimeout = null

const filteredOrders = computed(() => {
  if (!searchQuery.value) return orders.value
  
  const query = searchQuery.value.toLowerCase()
  return orders.value.filter(order => {
    const matchOrderNumber = order.order_number.toLowerCase().includes(query)
    const matchName = `${order.shipping_address.first_name} ${order.shipping_address.last_name}`.toLowerCase().includes(query)
    return matchOrderNumber || matchName
  })
})

const pendingCount = computed(() => {
  return orders.value.filter(o => o.status === 'pending').length
})

const shippedCount = computed(() => {
  return orders.value.filter(o => o.status === 'shipped').length
})

const debouncedSearch = () => {
  clearTimeout(searchTimeout)
  searchTimeout = setTimeout(() => {
    // Search is done client-side in filteredOrders
  }, 300)
}

const fetchOrders = async () => {
  try {
    loading.value = true
    const params = {
      skip: (currentPage.value - 1) * pageSize,
      limit: pageSize
    }
    
    if (statusFilter.value) params.status_filter = statusFilter.value

    const token = localStorage.getItem('access_token')
    const response = await axios.get('http://localhost:8000/api/orders/', {
      params,
      headers: { Authorization: `Bearer ${token}` }
    })
    orders.value = response.data
  } catch (err) {
    error.value = 'Failed to load orders'
    console.error('Fetch orders error:', err)
  } finally {
    loading.value = false
  }
}

const fetchUsers = async () => {
  try {
    const token = localStorage.getItem('access_token')
    const response = await axios.get('http://localhost:8000/api/users/', {
      headers: { Authorization: `Bearer ${token}` }
    })
    users.value = response.data
  } catch (err) {
    console.error('Fetch users error:', err)
  }
}

const getUserEmail = (userId) => {
  const user = users.value.find(u => u.id === userId)
  return user ? user.email : 'Unknown'
}

const getStatusClass = (status) => {
  const statusMap = {
    pending: 'status-pending',
    paid: 'status-paid',
    processing: 'status-processing',
    shipped: 'status-shipped',
    delivered: 'status-delivered',
    cancelled: 'status-cancelled'
  }
  return statusMap[status] || ''
}

const formatDate = (dateString) => {
  const date = new Date(dateString)
  return date.toLocaleDateString('en-GB', {
    year: 'numeric',
    month: 'short',
    day: 'numeric',
    hour: '2-digit',
    minute: '2-digit'
  })
}

const viewOrder = (order) => {
  selectedOrder.value = order
  showDetailsModal.value = true
}

const editOrder = (order) => {
  selectedOrder.value = order
  statusForm.value = {
    status: order.status,
    tracking_number: order.tracking_number || ''
  }
  showEditModal.value = true
}

const editOrderFromDetails = () => {
  showDetailsModal.value = false
  statusForm.value = {
    status: selectedOrder.value.status,
    tracking_number: selectedOrder.value.tracking_number || ''
  }
  showEditModal.value = true
}

const saveOrderStatus = async () => {
  try {
    saving.value = true
    const token = localStorage.getItem('access_token')
    
    await axios.patch(
      `http://localhost:8000/api/orders/${selectedOrder.value.id}/status`,
      null,
      {
        params: statusForm.value,
        headers: { Authorization: `Bearer ${token}` }
      }
    )
    
    closeEditModal()
    await fetchOrders()
  } catch (err) {
    alert('Failed to update order status')
    console.error('Update error:', err)
  } finally {
    saving.value = false
  }
}

const closeDetailsModal = () => {
  showDetailsModal.value = false
  selectedOrder.value = null
}

const closeEditModal = () => {
  showEditModal.value = false
  selectedOrder.value = null
  statusForm.value = {
    status: '',
    tracking_number: ''
  }
}

const nextPage = () => {
  currentPage.value++
  fetchOrders()
}

const prevPage = () => {
  if (currentPage.value > 1) {
    currentPage.value--
    fetchOrders()
  }
}

onMounted(() => {
  fetchOrders()
  fetchUsers()
})
</script>

<style lang="scss" scoped>
@import '../../assets/styles/variables.scss';

.order-management {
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

  &.pending {
    border-left-color: $warning-color;
  }

  &.shipped {
    border-left-color: $success-color;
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

.orders-table-container {
  background: white;
  border-radius: $border-radius-lg;
  box-shadow: $shadow-sm;
  overflow-x: auto;
}

.orders-table {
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

.order-number {
  font-weight: 600;
  font-family: monospace;
  color: $primary-color;
}

.customer-info {
  .customer-name {
    font-weight: 600;
    margin-bottom: 2px;
  }

  .customer-email {
    font-size: $font-size-small;
    color: $text-light;
  }
}

.items-count {
  font-size: $font-size-small;
  color: $text-light;
}

.total {
  font-weight: 700;
  color: $primary-color;
}

.status-badge {
  display: inline-block;
  padding: 4px 12px;
  border-radius: $border-radius-round;
  font-size: $font-size-small;
  font-weight: 600;
  text-transform: capitalize;

  &.status-pending {
    background: rgba(237, 137, 54, 0.1);
    color: $warning-color;
  }

  &.status-paid {
    background: rgba(113, 197, 93, 0.1);
    color: $primary-color;
  }

  &.status-processing {
    background: rgba(66, 153, 225, 0.1);
    color: #4299e1;
  }

  &.status-shipped {
    background: rgba(72, 187, 120, 0.1);
    color: $success-color;
  }

  &.status-delivered {
    background: rgba(72, 187, 120, 0.2);
    color: darken($success-color, 10%);
    font-weight: 700;
  }

  &.status-cancelled {
    background: rgba(237, 60, 13, 0.1);
    color: $error-color;
  }
}

.payment-method {
  text-transform: capitalize;
  font-size: $font-size-small;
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

  &:hover {
    background: $bg-light;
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

.no-orders {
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
  overflow-y: auto;
}

.modal {
  background: white;
  border-radius: $border-radius-lg;
  box-shadow: $shadow-lg;
  width: 100%;
  max-width: 600px;
  max-height: 90vh;
  overflow-y: auto;

  &.modal-large {
    max-width: 900px;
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
}

.order-details-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: $spacing-lg;
  margin-bottom: $spacing-lg;

  @media (max-width: $breakpoint-mobile) {
    grid-template-columns: 1fr;
  }
}

.detail-section {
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

.items-table {
  width: 100%;
  border-collapse: collapse;
  margin-top: $spacing-md;

  thead {
    background: $bg-light;
    
    th {
      padding: $spacing-sm;
      text-align: left;
      font-size: $font-size-small;
      color: $text-light;
      text-transform: uppercase;
      letter-spacing: 0.5px;
    }
  }

  tbody {
    td {
      padding: $spacing-sm;
      border-bottom: 1px solid $border-color;
    }
  }
}

.order-totals {
  margin-top: $spacing-md;
  padding-top: $spacing-md;
  border-top: 2px solid $border-color;
}

.total-row {
  display: flex;
  justify-content: space-between;
  padding: $spacing-xs 0;
  font-size: $font-size-base;

  &.grand-total {
    font-size: 1.2rem;
    font-weight: 700;
    color: $primary-color;
    padding-top: $spacing-sm;
    border-top: 2px solid $border-color;
    margin-top: $spacing-sm;
  }
}

.order-form {
  padding: $spacing-lg;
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
