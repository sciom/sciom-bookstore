<template>
  <div class="checkout">
    <div class="container py-4">
      <h1 class="mb-3">Checkout</h1>

      <div v-if="cartStore.items.length === 0" class="empty-cart card text-center py-4">
        <p>Your cart is empty. Add some items before checking out.</p>
        <router-link to="/books" class="btn btn-primary mt-2">Browse Books</router-link>
      </div>

      <div v-else class="checkout-content">
        <div class="checkout-form">
          <!-- Shipping Address -->
          <div class="card mb-3">
            <h2>Shipping Address</h2>
            
            <div class="form-group">
              <label class="form-label">Street Address *</label>
              <input 
                v-model="form.shipping_address.street" 
                type="text" 
                class="form-input"
                :class="{ 'input-error': errors.street }"
                placeholder="123 Main St"
                required
              />
              <span v-if="errors.street" class="error-message">{{ errors.street }}</span>
            </div>

            <div class="form-row">
              <div class="form-group">
                <label class="form-label">City *</label>
                <input 
                  v-model="form.shipping_address.city" 
                  type="text" 
                  class="form-input"
                  :class="{ 'input-error': errors.city }"
                  placeholder="Zagreb"
                  required
                />
                <span v-if="errors.city" class="error-message">{{ errors.city }}</span>
              </div>

              <div class="form-group">
                <label class="form-label">Postal Code *</label>
                <input 
                  v-model="form.shipping_address.postal_code" 
                  type="text" 
                  class="form-input"
                  :class="{ 'input-error': errors.postal_code }"
                  placeholder="10000"
                  required
                />
                <span v-if="errors.postal_code" class="error-message">{{ errors.postal_code }}</span>
              </div>
            </div>

            <div class="form-row">
              <div class="form-group">
                <label class="form-label">State/Region</label>
                <input 
                  v-model="form.shipping_address.state" 
                  type="text" 
                  class="form-input"
                  placeholder="Optional"
                />
              </div>

              <div class="form-group">
                <label class="form-label">Country *</label>
                <input 
                  v-model="form.shipping_address.country" 
                  type="text" 
                  class="form-input"
                  :class="{ 'input-error': errors.country }"
                  placeholder="Croatia"
                  required
                />
                <span v-if="errors.country" class="error-message">{{ errors.country }}</span>
              </div>
            </div>

            <div class="form-group">
              <label class="form-label">Phone Number *</label>
              <input 
                v-model="form.shipping_address.phone" 
                type="tel" 
                class="form-input"
                :class="{ 'input-error': errors.phone }"
                placeholder="+385 1 234 5678"
                required
              />
              <span v-if="errors.phone" class="error-message">{{ errors.phone }}</span>
            </div>
          </div>

          <!-- Payment Method -->
          <div class="card mb-3">
            <h2>Payment Method</h2>
            
            <div class="payment-methods">
              <!-- DISABLED: Stripe and PayPal require account setup -->
              <!-- 
              <label class="payment-option">
                <input 
                  type="radio" 
                  v-model="form.payment_method" 
                  value="stripe" 
                  name="payment"
                />
                <div class="option-content">
                  <span class="option-title">Credit/Debit Card</span>
                  <span class="option-subtitle">Powered by Stripe</span>
                </div>
              </label>

              <label class="payment-option">
                <input 
                  type="radio" 
                  v-model="form.payment_method" 
                  value="paypal" 
                  name="payment"
                />
                <div class="option-content">
                  <span class="option-title">PayPal</span>
                  <span class="option-subtitle">Pay with your PayPal account</span>
                </div>
              </label>
              -->

              <label class="payment-option">
                <input 
                  type="radio" 
                  v-model="form.payment_method" 
                  value="bank_transfer" 
                  name="payment"
                />
                <div class="option-content">
                  <span class="option-title">Bank Transfer (Manual Payment)</span>
                  <span class="option-subtitle warning">⚠️ You will receive bank details to complete payment manually</span>
                </div>
              </label>
            </div>
            
            <span v-if="errors.payment_method" class="error-message">{{ errors.payment_method }}</span>
          </div>

          <!-- Order Notes (Optional) -->
          <div class="card mb-3">
            <h2>Order Notes (Optional)</h2>
            <textarea 
              v-model="form.notes" 
              class="form-input"
              rows="4"
              placeholder="Any special instructions for delivery?"
            ></textarea>
          </div>
        </div>

        <!-- Order Summary -->
        <div class="order-summary">
          <div class="card">
            <h2>Order Summary</h2>

            <div class="summary-items">
              <div class="summary-item" v-for="item in cartStore.items" :key="item.id">
                <div class="item-info">
                  <span class="item-title">{{ item.title }}</span>
                  <span class="item-qty">x{{ item.quantity }}</span>
                </div>
                <span class="item-price">€{{ (item.price * item.quantity).toFixed(2) }}</span>
              </div>
            </div>

            <div class="summary-row">
              <span>Subtotal</span>
              <span>€{{ cartStore.subtotal.toFixed(2) }}</span>
            </div>

            <div class="summary-row">
              <span>Tax (5%)</span>
              <span>€{{ cartStore.tax.toFixed(2) }}</span>
            </div>

            <div class="summary-row">
              <span>Shipping</span>
              <span v-if="cartStore.shipping === 0" class="text-success">FREE</span>
              <span v-else>€{{ cartStore.shipping.toFixed(2) }}</span>
            </div>

            <div class="summary-row total-row">
              <strong>Total</strong>
              <strong>€{{ cartStore.total.toFixed(2) }}</strong>
            </div>

            <button 
              class="btn btn-primary btn-block"
              @click="handleCheckout"
              :disabled="processing"
            >
              <span v-if="processing">Processing...</span>
              <span v-else>Place Order</span>
            </button>

            <p class="secure-notice">
              🔒 Secure checkout - Your data is protected
            </p>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import { useRouter } from 'vue-router'
import { useCartStore } from '../stores/cart'
import { useAuthStore } from '../stores/auth'
import apiClient from '../api/client'

const router = useRouter()
const cartStore = useCartStore()
const authStore = useAuthStore()

const processing = ref(false)

const form = reactive({
  shipping_address: {
    street: '',
    city: '',
    state: '',
    postal_code: '',
    country: '',
    phone: ''
  },
  payment_method: 'bank_transfer',
  notes: ''
})

const errors = reactive({})

const validateForm = () => {
  const newErrors = {}

  if (!form.shipping_address.street?.trim()) {
    newErrors.street = 'Street address is required'
  }
  if (!form.shipping_address.city?.trim()) {
    newErrors.city = 'City is required'
  }
  if (!form.shipping_address.postal_code?.trim()) {
    newErrors.postal_code = 'Postal code is required'
  }
  if (!form.shipping_address.country?.trim()) {
    newErrors.country = 'Country is required'
  }
  if (!form.shipping_address.phone?.trim()) {
    newErrors.phone = 'Phone number is required'
  }
  if (!form.payment_method) {
    newErrors.payment_method = 'Please select a payment method'
  }

  Object.assign(errors, newErrors)
  return Object.keys(newErrors).length === 0
}

const handleCheckout = async () => {
  // Clear previous errors
  Object.keys(errors).forEach(key => delete errors[key])

  if (!validateForm()) {
    alert('Please fill in all required fields')
    return
  }

  processing.value = true

  try {
    // Prepare order data
    const orderData = {
      items: cartStore.items.map(item => ({
        book_id: item.id,
        title: item.title,
        price: item.price,
        quantity: item.quantity
      })),
      shipping_address: {
        street: form.shipping_address.street,
        city: form.shipping_address.city,
        state: form.shipping_address.state || null,
        postal_code: form.shipping_address.postal_code,
        country: form.shipping_address.country,
        phone: form.shipping_address.phone
      },
      payment_method: form.payment_method
    }

    // Send request to backend
    const response = await apiClient.post('/orders/checkout', orderData)

    // Clear cart
    cartStore.clearCart()

    // Redirect to confirmation page
    router.push({
      name: 'OrderConfirmation',
      params: { orderId: response.data.id }
    })

  } catch (error) {
    console.error('Checkout error:', error)
    
    if (error.response?.data?.detail) {
      alert(`Error: ${error.response.data.detail}`)
    } else {
      alert('An error occurred during checkout. Please try again.')
    }
  } finally {
    processing.value = false
  }
}
</script>

<style lang="scss" scoped>
@import '../assets/styles/variables.scss';

.empty-cart {
  padding: $spacing-xl;
  text-align: center;
}

.checkout-content {
  display: grid;
  grid-template-columns: 1fr 400px;
  gap: $spacing-lg;
  align-items: start;

  @media (max-width: $breakpoint-tablet) {
    grid-template-columns: 1fr;
  }
}

.checkout-form {
  .card {
    padding: $spacing-lg;
    margin-bottom: $spacing-md;

    h2 {
      font-size: 1.5rem;
      margin-bottom: $spacing-md;
      color: $text-color;
    }
  }
}

.form-row {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: $spacing-md;

  @media (max-width: $breakpoint-mobile) {
    grid-template-columns: 1fr;
  }
}

.payment-methods {
  display: flex;
  flex-direction: column;
  gap: $spacing-sm;
}

.payment-option {
  display: flex;
  align-items: center;
  gap: $spacing-sm;
  padding: $spacing-md;
  border: 2px solid $border-color;
  border-radius: $border-radius;
  cursor: pointer;
  transition: all 0.2s;

  &:hover {
    border-color: $primary-color;
    background: $bg-light;
  }

  input[type="radio"] {
    width: 20px;
    height: 20px;
  }

  input[type="radio"]:checked + .option-content {
    color: $primary-color;
  }

  &:has(input:checked) {
    border-color: $primary-color;
    background: rgba($primary-color, 0.05);
  }
}

.option-content {
  display: flex;
  flex-direction: column;
  
  .option-title {
    font-weight: 600;
    font-size: 1rem;
  }

  .option-subtitle {
    font-size: $font-size-small;
    color: $text-light;

    &.warning {
      color: $warning-color;
      font-weight: 500;
    }
  }
}

.order-summary {
  position: sticky;
  top: 100px;

  @media (max-width: $breakpoint-tablet) {
    position: static;
  }

  .card {
    padding: $spacing-lg;

    h2 {
      font-size: 1.5rem;
      margin-bottom: $spacing-md;
      color: $text-color;
    }
  }
}

.summary-items {
  border-bottom: 1px solid $border-color;
  padding-bottom: $spacing-md;
  margin-bottom: $spacing-md;
}

.summary-item {
  display: flex;
  justify-content: space-between;
  align-items: start;
  padding: $spacing-xs 0;

  .item-info {
    display: flex;
    flex-direction: column;
    gap: 2px;

    .item-title {
      font-size: 0.95rem;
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

.summary-row {
  display: flex;
  justify-content: space-between;
  padding: $spacing-sm 0;
  font-size: 1rem;

  &.total-row {
    border-top: 2px solid $border-color;
    margin-top: $spacing-sm;
    padding-top: $spacing-md;
    font-size: 1.25rem;
    color: $text-color;
  }
}

.text-success {
  color: $success-color;
  font-weight: 600;
}

.btn-block {
  width: 100%;
  margin-top: $spacing-md;
}

.secure-notice {
  text-align: center;
  font-size: $font-size-small;
  color: $text-muted;
  margin-top: $spacing-sm;
}

.input-error {
  border-color: $error-color;
}

.error-message {
  display: block;
  color: $error-color;
  font-size: $font-size-small;
  margin-top: $spacing-xs;
}
</style>
