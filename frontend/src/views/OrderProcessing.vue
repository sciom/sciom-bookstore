<template>
  <div class="order-processing">
    <div class="container py-4">
      <h1 class="page-title">Order Processing</h1>
      <p class="subtitle">Manage orders and update stock levels</p>

      <!-- Filters -->
      <div class="filters card mb-3">
        <div class="filter-group">
          <label class="filter-label">Status Filter:</label>
          <select v-model="statusFilter" class="form-select" @change="fetchOrders">
            <option value="">All Orders</option>
            <option value="awaiting_payment">Awaiting Payment</option>
            <option value="paid">Paid</option>
            <option value="processing">Processing</option>
            <option value="shipped">Shipped</option>
            <option value="delivered">Delivered</option>
            <option value="cancelled">Cancelled</option>
          </select>
        </div>
      </div>

      <div v-if="loading" class="text-center py-4">
        <p>Loading orders...</p>
      </div>

      <div v-else-if="error" class="card text-center py-4">
        <p class="text-error">{{ error }}</p>
        <button @click="fetchOrders" class="btn btn-primary mt-2">Retry</button>
      </div>

      <div v-else-if="orders.length === 0" class="card text-center py-4">
        <p>No orders found</p>
      </div>

      <div v-else class="orders-list">
        <div v-for="order in orders" :key="order.id" class="order-card card mb-3">
          <div class="order-header">
            <div class="order-info">
              <h3>#{{ order.order_number }}</h3>
              <p class="order-date">{{ formatDate(order.created_at) }}</p>
              <p class="customer-email">Customer: {{ order.user_id }}</p>
            </div>
            <div class="order-status">
              <span class="badge" :class="`badge-${order.status}`">
                {{ formatStatus(order.status) }}
              </span>
            </div>
          </div>

          <div class="order-body">
            <!-- Items -->
            <div class="order-items">
              <h4>Items</h4>
              <div class="items-table">
                <table>
                  <thead>
                    <tr>
                      <th>Book</th>
                      <th>Price</th>
                      <th>Qty</th>
                      <th>Subtotal</th>
                      <th>Stock Actions</th>
                    </tr>
                  </thead>
                  <tbody>
                    <tr v-for="item in order.items" :key="item.book_id">
                      <td>{{ item.title }}</td>
                      <td>€{{ item.price.toFixed(2) }}</td>
                      <td>{{ item.quantity }}</td>
                      <td>€{{ (item.price * item.quantity).toFixed(2) }}</td>
                      <td>
                        <button 
                          class="btn btn-sm btn-outline"
                          @click="openStockModal(item.book_id, item.title)"
                        >
                          Update Stock
                        </button>
                      </td>
                    </tr>
                  </tbody>
                </table>
              </div>
            </div>

            <!-- Order Summary -->
            <div class="order-summary">
              <div class="summary-row">
                <span>Payment Method:</span>
                <strong>{{ formatPaymentMethod(order.payment_method) }}</strong>
              </div>
              <div class="summary-row">
                <span>Subtotal:</span>
                <span>€{{ order.subtotal.toFixed(2) }}</span>
              </div>
              <div class="summary-row">
                <span>Tax:</span>
                <span>€{{ order.tax.toFixed(2) }}</span>
              </div>
              <div class="summary-row">
                <span>Shipping:</span>
                <span v-if="order.shipping === 0">FREE</span>
                <span v-else>€{{ order.shipping.toFixed(2) }}</span>
              </div>
              <div class="summary-row total">
                <strong>Total:</strong>
                <strong>€{{ order.total.toFixed(2) }}</strong>
              </div>
            </div>

            <!-- Shipping Address -->
            <div class="shipping-info">
              <h4>Shipping Address</h4>
              <p>
                {{ order.shipping_address.street }}<br>
                {{ order.shipping_address.city }}, {{ order.shipping_address.postal_code }}<br>
                {{ order.shipping_address.country }}<br>
                Phone: {{ order.shipping_address.phone }}
              </p>
            </div>
          </div>

          <!-- Actions -->
          <div class="order-footer">
            <div class="status-update">
              <label class="form-label">Update Status:</label>
              <select 
                v-model="orderUpdates[order.id]" 
                class="form-select"
                @change="updateOrderStatus(order.id)"
              >
                <option value="">-- Select Status --</option>
                <option value="paid">Mark as Paid</option>
                <option value="processing">Mark as Processing</option>
                <option value="shipped">Mark as Shipped</option>
                <option value="delivered">Mark as Delivered</option>
                <option value="cancelled">Cancel Order</option>
              </select>
            </div>
            <div v-if="orderUpdates[order.id] === 'shipped'" class="tracking-input">
              <input 
                v-model="trackingNumbers[order.id]" 
                type="text" 
                class="form-input"
                placeholder="Tracking Number"
              />
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Stock Update Modal -->
    <div v-if="showStockModal" class="modal-overlay" @click="closeStockModal">
      <div class="modal-content" @click.stop>
        <h3>Update Stock</h3>
        <p><strong>{{ selectedBook.title }}</strong></p>
        
        <div class="form-group">
          <label class="form-label">New Stock Quantity:</label>
          <input 
            v-model.number="newStock" 
            type="number" 
            min="0"
            class="form-input"
            placeholder="Enter stock quantity"
          />
        </div>

        <div class="modal-actions">
          <button @click="closeStockModal" class="btn btn-outline">Cancel</button>
          <button @click="updateStock" class="btn btn-primary" :disabled="updatingStock">
            {{ updatingStock ? 'Updating...' : 'Update Stock' }}
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '../stores/auth'
import apiClient from '../api/client'

const router = useRouter()
const authStore = useAuthStore()

const orders = ref([])
const loading = ref(true)
const error = ref(null)
const statusFilter = ref('')

const orderUpdates = reactive({})
const trackingNumbers = reactive({})

// Stock modal
const showStockModal = ref(false)
const selectedBook = ref({ id: '', title: '' })
const newStock = ref(0)
const updatingStock = ref(false)

const formatDate = (dateString) => {
  const date = new Date(dateString)
  return date.toLocaleDateString('en-US', { 
    year: 'numeric', 
    month: 'short', 
    day: 'numeric',
    hour: '2-digit',
    minute: '2-digit'
  })
}

const formatStatus = (status) => {
  const statusMap = {
    'pending': 'Pending',
    'paid': 'Paid',
    'awaiting_payment': 'Awaiting Payment',
    'processing': 'Processing',
    'shipped': 'Shipped',
    'delivered': 'Delivered',
    'cancelled': 'Cancelled'
  }
  return statusMap[status] || status.toUpperCase()
}

const formatPaymentMethod = (method) => {
  const methodMap = {
    'stripe': 'Credit/Debit Card',
    'paypal': 'PayPal',
    'bank_transfer': 'Bank Transfer'
  }
  return methodMap[method] || method
}

const fetchOrders = async () => {
  loading.value = true
  error.value = null
  
  try {
    const params = {}
    if (statusFilter.value) {
      params.status_filter = statusFilter.value
    }
    
    const response = await apiClient.get('/orders/', { params })
    orders.value = response.data
  } catch (err) {
    console.error('Error fetching orders:', err)
    error.value = err.response?.data?.detail || 'Failed to load orders'
  } finally {
    loading.value = false
  }
}

const updateOrderStatus = async (orderId) => {
  const newStatus = orderUpdates[orderId]
  if (!newStatus) return

  try {
    const params = { status: newStatus }
    if (newStatus === 'shipped' && trackingNumbers[orderId]) {
      params.tracking_number = trackingNumbers[orderId]
    }

    await apiClient.patch(`/orders/${orderId}/status`, null, { params })
    
    // Refresh orders
    await fetchOrders()
    
    // Clear selection
    delete orderUpdates[orderId]
    delete trackingNumbers[orderId]
    
    alert('Order status updated successfully')
  } catch (err) {
    console.error('Error updating order:', err)
    alert(err.response?.data?.detail || 'Failed to update order status')
  }
}

const openStockModal = (bookId, bookTitle) => {
  selectedBook.value = { id: bookId, title: bookTitle }
  newStock.value = 0
  showStockModal.value = true
}

const closeStockModal = () => {
  showStockModal.value = false
  selectedBook.value = { id: '', title: '' }
  newStock.value = 0
}

const updateStock = async () => {
  if (newStock.value < 0) {
    alert('Stock cannot be negative')
    return
  }

  updatingStock.value = true
  
  try {
    await apiClient.patch(`/books/${selectedBook.value.id}/stock`, null, {
      params: { stock: newStock.value }
    })
    
    alert(`Stock updated successfully for ${selectedBook.value.title}`)
    closeStockModal()
  } catch (err) {
    console.error('Error updating stock:', err)
    alert(err.response?.data?.detail || 'Failed to update stock')
  } finally {
    updatingStock.value = false
  }
}

onMounted(() => {
  if (!authStore.isOrderManager) {
    router.push('/')
    return
  }
  fetchOrders()
})
</script>

<style lang="scss" scoped>
@import '../assets/styles/variables.scss';

.page-title {
  margin-bottom: $spacing-xs;
  color: $text-color;
}

.subtitle {
  color: $text-muted;
  margin-bottom: $spacing-lg;
}

.filters {
  padding: $spacing-md;

  .filter-group {
    display: flex;
    align-items: center;
    gap: $spacing-sm;

    .filter-label {
      font-weight: 600;
      color: $text-color;
    }

    .form-select {
      max-width: 250px;
    }
  }
}

.order-card {
  .order-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: $spacing-lg;
    background: $bg-light;
    border-bottom: 2px solid $border-color;

    h3 {
      margin: 0 0 $spacing-xs 0;
      font-size: 1.25rem;
      color: $text-color;
    }

    .order-date {
      font-size: $font-size-small;
      color: $text-muted;
      margin: 0;
    }

    .customer-email {
      font-size: $font-size-small;
      color: $text-light;
      margin: $spacing-xs 0 0 0;
    }
  }

  .order-body {
    padding: $spacing-lg;

    h4 {
      font-size: 1rem;
      font-weight: 600;
      color: $text-color;
      margin-bottom: $spacing-sm;
    }
  }

  .order-footer {
    display: flex;
    align-items: center;
    gap: $spacing-md;
    padding: $spacing-lg;
    background: $bg-light;
    border-top: 1px solid $border-color;

    .status-update {
      flex: 1;
      display: flex;
      align-items: center;
      gap: $spacing-sm;

      .form-label {
        margin: 0;
        white-space: nowrap;
      }

      .form-select {
        flex: 1;
        max-width: 250px;
      }
    }

    .tracking-input {
      flex: 1;
    }
  }
}

.items-table {
  overflow-x: auto;
  margin-bottom: $spacing-lg;

  table {
    width: 100%;
    border-collapse: collapse;

    th, td {
      padding: $spacing-sm;
      text-align: left;
      border-bottom: 1px solid $border-color;
    }

    th {
      background: $bg-light;
      font-weight: 600;
      color: $text-color;
    }

    td {
      color: $text-color;
    }
  }
}

.order-summary, .shipping-info {
  margin-top: $spacing-lg;
  padding-top: $spacing-lg;
  border-top: 1px solid $border-color;

  .summary-row {
    display: flex;
    justify-content: space-between;
    padding: $spacing-xs 0;

    &.total {
      border-top: 2px solid $border-color;
      margin-top: $spacing-sm;
      padding-top: $spacing-sm;
      font-size: 1.1rem;
    }
  }
}

.badge {
  padding: 6px 14px;
  border-radius: 50px;
  font-size: 0.875rem;
  font-weight: 600;
  text-transform: uppercase;

  &.badge-pending {
    background: $warning-color;
    color: white;
  }

  &.badge-paid {
    background: $success-color;
    color: white;
  }

  &.badge-awaiting_payment {
    background: #f59e0b;
    color: white;
  }

  &.badge-processing {
    background: #3b82f6;
    color: white;
  }

  &.badge-shipped {
    background: #8b5cf6;
    color: white;
  }

  &.badge-delivered {
    background: $primary-color;
    color: white;
  }

  &.badge-cancelled {
    background: $error-color;
    color: white;
  }
}

.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.7);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
}

.modal-content {
  background: white;
  padding: $spacing-xl;
  border-radius: $border-radius;
  max-width: 500px;
  width: 90%;

  h3 {
    margin-top: 0;
    margin-bottom: $spacing-md;
    color: $text-color;
  }

  .modal-actions {
    display: flex;
    justify-content: flex-end;
    gap: $spacing-sm;
    margin-top: $spacing-lg;
  }
}

.text-error {
  color: $error-color;
}
</style>
