<template>
  <div class="order-confirmation">
    <div class="container py-4">
      <div v-if="loading" class="text-center py-4">
        <p>Loading order details...</p>
      </div>

      <div v-else-if="error" class="card text-center py-4">
        <h2>Error</h2>
        <p class="text-muted">{{ error }}</p>
        <router-link to="/" class="btn btn-primary mt-2">Go to Home</router-link>
      </div>

      <div v-else-if="order" class="confirmation-content">
        <div class="success-header card text-center mb-3">
          <div class="success-icon">✓</div>
          <h1>Order Confirmed!</h1>
          <p class="order-number">Order #{{ order.order_number }}</p>
          <p class="text-muted">Thank you for your purchase. We've received your order and will process it shortly.</p>
        </div>

        <!-- Bank Transfer Instructions -->
        <div v-if="order.payment_method === 'bank_transfer' && order.bank_details" class="bank-transfer-info card mb-3">
          <h2>📋 Bank Transfer Payment Instructions</h2>
          
          <div class="alert alert-warning mb-3">
            ⚠️ <strong>Action Required:</strong> Your order has been created. To complete your purchase, please make a bank transfer to our account using the details below within 3 business days. Once we receive and verify your payment, we will process and ship your order.
          </div>

          <h3 class="section-title">Transfer To (Recipient):</h3>
          <div class="bank-detail-row">
            <span class="bank-label">Company Name:</span>
            <span class="bank-value">{{ order.bank_details.account_name }}</span>
          </div>

          <div class="bank-detail-row">
            <span class="bank-label">Bank Name:</span>
            <span class="bank-value">{{ order.bank_details.bank_name }}</span>
          </div>

          <div class="bank-detail-row highlight-row">
            <span class="bank-label">IBAN:</span>
            <span class="bank-value highlight">{{ order.bank_details.iban }}</span>
          </div>

          <div class="bank-detail-row highlight-row">
            <span class="bank-label">SWIFT/BIC Code:</span>
            <span class="bank-value highlight">{{ order.bank_details.swift_bic }}</span>
          </div>

          <h3 class="section-title mt-3">Payment Details:</h3>
          <div class="bank-detail-row highlight-row">
            <span class="bank-label">Amount to Transfer:</span>
            <span class="bank-value highlight amount">€{{ order.total.toFixed(2) }} {{ order.currency }}</span>
          </div>

          <div class="bank-detail-row highlight-row">
            <span class="bank-label">Payment Reference (IMPORTANT!):</span>
            <span class="bank-value highlight reference">{{ order.bank_details.reference }}</span>
          </div>

          <div class="bank-detail-row">
            <span class="bank-label">Order Number:</span>
            <span class="bank-value">{{ order.order_number }}</span>
          </div>

          <div class="alert alert-info mt-3">
            💡 <strong>Important Instructions:</strong>
            <ul>
              <li>Log into your online banking or visit your bank branch</li>
              <li>Make a transfer for <strong>exactly €{{ order.total.toFixed(2) }}</strong> to the IBAN above</li>
              <li><strong>MUST include payment reference:</strong> <code>{{ order.bank_details.reference }}</code> (this helps us identify your payment)</li>
              <li>Payment will be verified manually by our team within 1-3 business days</li>
              <li>You will receive an email confirmation once payment is verified and your order is being processed</li>
            </ul>
          </div>

          <div class="alert alert-warning mt-2">
            ⏰ <strong>Payment Deadline:</strong> Please complete the bank transfer within 3 business days. Orders not paid within this time may be cancelled.
          </div>
        </div>

        <div class="order-details card mb-3">
          <h2>Order Details</h2>
          
          <div class="detail-row">
            <span class="detail-label">Order Number:</span>
            <span class="detail-value">{{ order.order_number }}</span>
          </div>

          <div class="detail-row">
            <span class="detail-label">Order Date:</span>
            <span class="detail-value">{{ formatDate(order.created_at) }}</span>
          </div>

          <div class="detail-row">
            <span class="detail-label">Status:</span>
            <span class="badge" :class="`badge-${order.status}`">{{ order.status.toUpperCase() }}</span>
          </div>

          <div class="detail-row">
            <span class="detail-label">Payment Method:</span>
            <span class="detail-value">
              {{ order.payment_method === 'stripe' ? 'Credit/Debit Card' : 
                 order.payment_method === 'paypal' ? 'PayPal' : 
                 'Bank Transfer' }}
            </span>
          </div>
        </div>

        <div class="order-items card mb-3">
          <h2>Items Ordered</h2>
          
          <div class="items-list">
            <div class="item-row" v-for="item in order.items" :key="item.book_id">
              <div class="item-info">
                <span class="item-title">{{ item.title }}</span>
                <span class="item-qty">Quantity: {{ item.quantity }}</span>
              </div>
              <span class="item-price">€{{ (item.price * item.quantity).toFixed(2) }}</span>
            </div>
          </div>

          <div class="order-summary">
            <div class="summary-row">
              <span>Subtotal</span>
              <span>€{{ order.subtotal.toFixed(2) }}</span>
            </div>
            <div class="summary-row">
              <span>Tax</span>
              <span>€{{ order.tax.toFixed(2) }}</span>
            </div>
            <div class="summary-row">
              <span>Shipping</span>
              <span v-if="order.shipping === 0" class="text-success">FREE</span>
              <span v-else>€{{ order.shipping.toFixed(2) }}</span>
            </div>
            <div class="summary-row total-row">
              <strong>Total</strong>
              <strong>€{{ order.total.toFixed(2) }}</strong>
            </div>
          </div>
        </div>

        <div class="shipping-address card mb-3">
          <h2>Shipping Address</h2>
          <p>
            {{ order.shipping_address.street }}<br>
            {{ order.shipping_address.city }}<template v-if="order.shipping_address.state">, {{ order.shipping_address.state }}</template> {{ order.shipping_address.postal_code }}<br>
            {{ order.shipping_address.country }}<br>
            Phone: {{ order.shipping_address.phone }}
          </p>
        </div>

        <div class="actions card text-center">
          <p class="text-muted mb-3">
            A confirmation email has been sent to {{ authStore.user?.email }}
          </p>
          <router-link to="/orders" class="btn btn-primary mr-2">View All Orders</router-link>
          <router-link to="/books" class="btn btn-outline">Continue Shopping</router-link>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useAuthStore } from '../stores/auth'
import apiClient from '../api/client'

const route = useRoute()
const router = useRouter()
const authStore = useAuthStore()

const order = ref(null)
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

const fetchOrder = async () => {
  try {
    const orderId = route.params.orderId
    if (!orderId) {
      error.value = 'Order ID not provided'
      return
    }

    const response = await apiClient.get(`/orders/${orderId}`)
    order.value = response.data
  } catch (err) {
    console.error('Error fetching order:', err)
    error.value = err.response?.data?.detail || 'Failed to load order details'
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  if (!authStore.isAuthenticated) {
    router.push('/login')
    return
  }
  fetchOrder()
})
</script>

<style lang="scss" scoped>
@import '../assets/styles/variables.scss';

.confirmation-content {
  max-width: 800px;
  margin: 0 auto;
}

.success-header {
  padding: $spacing-xl;

  .success-icon {
    width: 80px;
    height: 80px;
    border-radius: 50%;
    background: $success-color;
    color: white;
    font-size: 3rem;
    display: flex;
    align-items: center;
    justify-content: center;
    margin: 0 auto $spacing-md;
  }

  h1 {
    color: $text-color;
    margin-bottom: $spacing-xs;
  }

  .order-number {
    font-size: 1.25rem;
    font-weight: 600;
    color: $primary-color;
    margin-bottom: $spacing-sm;
  }
}

.card {
  padding: $spacing-lg;

  h2 {
    font-size: 1.5rem;
    margin-bottom: $spacing-md;
    color: $text-color;
    border-bottom: 2px solid $border-color;
    padding-bottom: $spacing-sm;
  }
}

.detail-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: $spacing-sm 0;
  border-bottom: 1px solid $bg-light;

  &:last-child {
    border-bottom: none;
  }

  .detail-label {
    font-weight: 600;
    color: $text-light;
  }

  .detail-value {
    color: $text-color;
  }
}

.badge {
  padding: 4px 12px;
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

  &.badge-awaiting_payment {
    background: #f59e0b;
    color: white;
  }
}

.items-list {
  margin-bottom: $spacing-md;
}

.item-row {
  display: flex;
  justify-content: space-between;
  align-items: start;
  padding: $spacing-sm 0;
  border-bottom: 1px solid $bg-light;

  &:last-child {
    border-bottom: none;
  }

  .item-info {
    display: flex;
    flex-direction: column;
    gap: 2px;

    .item-title {
      font-size: 1rem;
      color: $text-color;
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

.order-summary {
  border-top: 2px solid $border-color;
  padding-top: $spacing-md;
  margin-top: $spacing-md;
}

.summary-row {
  display: flex;
  justify-content: space-between;
  padding: $spacing-xs 0;
  font-size: 1rem;

  &.total-row {
    border-top: 2px solid $border-color;
    margin-top: $spacing-sm;
    padding-top: $spacing-sm;
    font-size: 1.25rem;
    color: $text-color;
  }
}

.text-success {
  color: $success-color;
  font-weight: 600;
}

.shipping-address {
  p {
    line-height: 1.8;
    color: $text-color;
  }
}

.actions {
  .mr-2 {
    margin-right: $spacing-sm;
  }
}

.bank-transfer-info {
  background: #fffbeb;
  border: 2px solid #fbbf24;

  h2 {
    color: #92400e;
  }

  h3.section-title {
    font-size: 1.1rem;
    color: #92400e;
    font-weight: 700;
    margin: $spacing-md 0 $spacing-sm 0;
    border-bottom: 1px solid #fbbf24;
    padding-bottom: $spacing-xs;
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

  &.alert-info {
    background: #dbeafe;
    border: 1px solid #3b82f6;
    color: #1e3a8a;

    ul {
      margin: $spacing-sm 0 0 0;
      padding-left: $spacing-lg;
      
      li {
        margin: $spacing-xs 0;
      }
    }

    code {
      background: #1e3a8a;
      color: white;
      padding: 2px 6px;
      border-radius: 4px;
      font-family: 'Courier New', monospace;
      font-weight: 600;
    }
  }
}

.bank-detail-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: $spacing-sm $spacing-md;
  margin: $spacing-xs 0;
  background: white;
  border-radius: $border-radius;
  border: 1px solid #e5e7eb;

  &.highlight-row {
    background: #fef3c7;
    border: 2px solid #fbbf24;
  }

  .bank-label {
    font-weight: 600;
    color: $text-light;
    font-size: 0.95rem;
  }

  .bank-value {
    color: $text-color;
    font-size: 1rem;
    text-align: right;

    &.highlight {
      font-weight: 700;
      color: #92400e;
      font-family: 'Courier New', monospace;
      font-size: 1.05rem;

      &.amount {
        font-size: 1.3rem;
        color: $primary-color;
      }

      &.reference {
        font-size: 1.1rem;
        background: #92400e;
        color: white;
        padding: 4px 8px;
        border-radius: 4px;
      }
    }
  }
}
</style>
