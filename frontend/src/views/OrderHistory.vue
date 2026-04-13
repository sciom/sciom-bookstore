<template>
  <div class="order-history">
    <div class="container py-4">
      <h1 class="page-title">My Orders</h1>

      <div v-if="loading" class="text-center py-4">
        <p>Loading your orders...</p>
      </div>

      <div v-else-if="error" class="card text-center py-4">
        <p class="text-error">{{ error }}</p>
        <button @click="fetchOrders" class="btn btn-primary mt-2">Try Again</button>
      </div>

      <div v-else-if="orders.length === 0" class="card text-center py-4">
        <h2>No Orders Yet</h2>
        <p class="text-muted">You haven't placed any orders yet.</p>
        <router-link to="/books" class="btn btn-primary mt-2">Start Shopping</router-link>
      </div>

      <div v-else class="orders-list">
        <div v-for="order in orders" :key="order.id" class="order-card card mb-3">
          <div class="order-header">
            <div class="order-info">
              <h3 class="order-number">Order #{{ order.order_number }}</h3>
              <p class="order-date">{{ formatDate(order.created_at) }}</p>
            </div>
            <div class="order-status">
              <span class="badge" :class="`badge-${order.status}`">
                {{ formatStatus(order.status) }}
              </span>
            </div>
          </div>

          <div class="order-body">
            <!-- Order Items -->
            <div class="order-items">
              <h4>Items ({{ order.items.length }})</h4>
              <div class="item-list">
                <div v-for="item in order.items" :key="item.book_id" class="order-item">
                  <div class="item-details">
                    <span class="item-title">{{ item.title }}</span>
                    <span class="item-qty">Qty: {{ item.quantity }}</span>
                  </div>
                  <span class="item-price">€{{ (item.price * item.quantity).toFixed(2) }}</span>
                </div>
              </div>
            </div>

            <!-- Order Summary -->
            <div class="order-summary">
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
                <span v-if="order.shipping === 0" class="text-success">FREE</span>
                <span v-else>€{{ order.shipping.toFixed(2) }}</span>
              </div>
              <div class="summary-row total-row">
                <strong>Total:</strong>
                <strong>€{{ order.total.toFixed(2) }}</strong>
              </div>
            </div>

            <!-- Payment & Shipping Info -->
            <div class="order-meta">
              <div class="meta-item">
                <span class="meta-label">Payment Method:</span>
                <span class="meta-value">{{ formatPaymentMethod(order.payment_method) }}</span>
              </div>
              <div class="meta-item">
                <span class="meta-label">Shipping Address:</span>
                <span class="meta-value">
                  {{ order.shipping_address.street }}, 
                  {{ order.shipping_address.city }}, 
                  {{ order.shipping_address.country }}
                </span>
              </div>
              <div v-if="order.tracking_number" class="meta-item">
                <span class="meta-label">Tracking Number:</span>
                <span class="meta-value tracking">{{ order.tracking_number }}</span>
              </div>
            </div>

            <!-- Bank Transfer Alert -->
            <div v-if="order.payment_method === 'bank_transfer' && order.status === 'awaiting_payment'" 
                 class="alert alert-warning mt-3">
              ⚠️ <strong>Payment Pending:</strong> Please complete your bank transfer to process this order.
              <router-link :to="`/order-confirmation/${order.id}`" class="alert-link">
                View Payment Instructions
              </router-link>
            </div>
          </div>

          <div class="order-footer">
            <router-link :to="`/order-confirmation/${order.id}`" class="btn btn-outline">
              View Details
            </router-link>
            <button 
              v-if="order.status === 'delivered'" 
              class="btn btn-primary"
              @click="reorder(order)"
            >
              Reorder
            </button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '../stores/auth'
import { useCartStore } from '../stores/cart'
import apiClient from '../api/client'

const router = useRouter()
const authStore = useAuthStore()
const cartStore = useCartStore()

const orders = ref([])
const loading = ref(true)
const error = ref(null)

const formatDate = (dateString) => {
  const date = new Date(dateString)
  return date.toLocaleDateString('en-US', { 
    year: 'numeric', 
    month: 'long', 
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
    const response = await apiClient.get('/orders/my-orders')
    orders.value = response.data
  } catch (err) {
    console.error('Error fetching orders:', err)
    error.value = err.response?.data?.detail || 'Failed to load orders'
  } finally {
    loading.value = false
  }
}

const reorder = async (order) => {
  // Add all items from the order to cart
  for (const item of order.items) {
    // Fetch the book to get current details
    try {
      const response = await apiClient.get(`/books/${item.book_id}`)
      const book = response.data
      
      // Add to cart
      cartStore.addToCart({
        id: book.id,
        title: book.title,
        price: book.price,
        image_url: book.image_url
      }, item.quantity)
    } catch (err) {
      console.error('Error adding item to cart:', err)
    }
  }
  
  // Redirect to cart
  router.push('/cart')
}

onMounted(() => {
  if (!authStore.isAuthenticated) {
    router.push('/login')
    return
  }
  fetchOrders()
})
</script>

<style lang="scss" scoped>
@import '../assets/styles/variables.scss';

.page-title {
  margin-bottom: $spacing-lg;
  color: $text-color;
}

.orders-list {
  display: flex;
  flex-direction: column;
  gap: $spacing-lg;
}

.order-card {
  padding: 0;
  overflow: hidden;
}

.order-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: $spacing-lg;
  background: $bg-light;
  border-bottom: 2px solid $border-color;

  .order-info {
    .order-number {
      font-size: 1.25rem;
      font-weight: 700;
      color: $text-color;
      margin-bottom: $spacing-xs;
    }

    .order-date {
      font-size: $font-size-small;
      color: $text-muted;
      margin: 0;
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

.order-body {
  padding: $spacing-lg;
}

.order-items {
  margin-bottom: $spacing-lg;

  h4 {
    font-size: 1rem;
    font-weight: 600;
    color: $text-color;
    margin-bottom: $spacing-sm;
  }

  .item-list {
    display: flex;
    flex-direction: column;
    gap: $spacing-sm;
  }

  .order-item {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: $spacing-sm;
    background: $bg-light;
    border-radius: $border-radius;

    .item-details {
      display: flex;
      flex-direction: column;
      gap: 2px;

      .item-title {
        font-size: 0.95rem;
        color: $text-color;
        font-weight: 500;
      }

      .item-qty {
        font-size: $font-size-small;
        color: $text-muted;
      }
    }

    .item-price {
      font-weight: 600;
      color: $text-color;
    }
  }
}

.order-summary {
  border-top: 1px solid $border-color;
  border-bottom: 1px solid $border-color;
  padding: $spacing-md 0;
  margin-bottom: $spacing-lg;

  .summary-row {
    display: flex;
    justify-content: space-between;
    padding: $spacing-xs 0;
    font-size: 0.95rem;

    &.total-row {
      border-top: 2px solid $border-color;
      margin-top: $spacing-sm;
      padding-top: $spacing-sm;
      font-size: 1.1rem;
      color: $text-color;
    }
  }

  .text-success {
    color: $success-color;
    font-weight: 600;
  }
}

.order-meta {
  display: flex;
  flex-direction: column;
  gap: $spacing-sm;

  .meta-item {
    display: flex;
    flex-direction: column;
    gap: 2px;

    .meta-label {
      font-size: $font-size-small;
      font-weight: 600;
      color: $text-light;
      text-transform: uppercase;
    }

    .meta-value {
      font-size: 0.95rem;
      color: $text-color;

      &.tracking {
        font-family: 'Courier New', monospace;
        font-weight: 600;
        color: $primary-color;
      }
    }
  }
}

.alert {
  padding: $spacing-md;
  border-radius: $border-radius;
  line-height: 1.6;
  
  &.alert-warning {
    background: #fef3c7;
    border: 1px solid #fbbf24;
    color: #92400e;
  }

  .alert-link {
    color: #92400e;
    font-weight: 600;
    text-decoration: underline;
    margin-left: $spacing-xs;

    &:hover {
      color: #78350f;
    }
  }
}

.order-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: $spacing-lg;
  background: $bg-light;
  border-top: 1px solid $border-color;
  gap: $spacing-sm;

  @media (max-width: $breakpoint-mobile) {
    flex-direction: column;

    .btn {
      width: 100%;
    }
  }
}

.text-error {
  color: $error-color;
  font-weight: 600;
}
</style>
