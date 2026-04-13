<template>
  <div class="cart">
    <div class="container py-4">
      <h1 class="mb-3">Shopping Cart</h1>

      <div v-if="cartStore.items.length === 0" class="empty-cart card text-center py-4">
        <div class="empty-icon">🛒</div>
        <h2>Your cart is empty</h2>
        <p class="text-muted mb-3">Add some books to get started!</p>
        <router-link to="/books" class="btn btn-primary">Browse Books</router-link>
      </div>

      <div v-else class="cart-content">
        <div class="cart-items card mb-3">
          <div class="cart-item" v-for="item in cartStore.items" :key="item.id">
            <div class="item-image">
              <img 
                v-if="item.cover_image" 
                :src="`http://localhost:8000/uploads/${item.cover_image}`" 
                :alt="item.title"
              />
              <div v-else class="image-placeholder">No Image</div>
            </div>

            <div class="item-details">
              <h3>{{ item.title }}</h3>
              <p class="item-author">by {{ item.author }}</p>
              <p class="item-price">€{{ item.price.toFixed(2) }}</p>
            </div>

            <div class="item-quantity">
              <label>Quantity</label>
              <div class="quantity-controls">
                <button 
                  class="btn-quantity" 
                  @click="decreaseQuantity(item.id, item.quantity)"
                  :disabled="item.quantity <= 1"
                >
                  -
                </button>
                <input 
                  type="number" 
                  :value="item.quantity" 
                  @input="updateQuantity(item.id, $event.target.value)"
                  min="1"
                  class="quantity-input"
                />
                <button 
                  class="btn-quantity" 
                  @click="increaseQuantity(item.id, item.quantity)"
                >
                  +
                </button>
              </div>
            </div>

            <div class="item-total">
              <p class="total-label">Total</p>
              <p class="total-price">€{{ (item.price * item.quantity).toFixed(2) }}</p>
            </div>

            <button class="btn-remove" @click="removeItem(item.id)" title="Remove item">
              ✕
            </button>
          </div>
        </div>

        <div class="cart-summary card">
          <h2>Order Summary</h2>
          
          <div class="summary-row">
            <span>Subtotal</span>
            <span>€{{ cartStore.subtotal.toFixed(2) }}</span>
          </div>

          <div class="summary-row">
            <span>Tax (10%)</span>
            <span>€{{ cartStore.tax.toFixed(2) }}</span>
          </div>

          <div class="summary-row">
            <span>Shipping</span>
            <span v-if="cartStore.shipping === 0" class="text-success">FREE</span>
            <span v-else>€{{ cartStore.shipping.toFixed(2) }}</span>
          </div>

          <div v-if="cartStore.subtotal < 50 && cartStore.subtotal > 0" class="shipping-notice">
            Add €{{ (50 - cartStore.subtotal).toFixed(2) }} more for free shipping!
          </div>

          <div class="summary-row total-row">
            <strong>Total</strong>
            <strong>€{{ cartStore.total.toFixed(2) }}</strong>
          </div>

          <router-link to="/checkout" class="btn btn-primary btn-block">
            Proceed to Checkout
          </router-link>

          <router-link to="/books" class="btn btn-outline btn-block mt-2">
            Continue Shopping
          </router-link>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { useCartStore } from '../stores/cart'

const cartStore = useCartStore()

const removeItem = (id) => {
  if (confirm('Remove this item from cart?')) {
    cartStore.removeItem(id)
  }
}

const updateQuantity = (id, value) => {
  const quantity = parseInt(value) || 1
  cartStore.updateQuantity(id, quantity)
}

const increaseQuantity = (id, currentQuantity) => {
  cartStore.updateQuantity(id, currentQuantity + 1)
}

const decreaseQuantity = (id, currentQuantity) => {
  if (currentQuantity > 1) {
    cartStore.updateQuantity(id, currentQuantity - 1)
  }
}
</script>

<style lang="scss" scoped>
@import '../assets/styles/variables.scss';

.empty-cart {
  padding: $spacing-xl;

  .empty-icon {
    font-size: 4rem;
    margin-bottom: $spacing-md;
  }

  h2 {
    color: $text-color;
    margin-bottom: $spacing-sm;
  }
}

.cart-content {
  display: grid;
  grid-template-columns: 1fr 350px;
  gap: $spacing-lg;
  align-items: start;

  @media (max-width: $breakpoint-tablet) {
    grid-template-columns: 1fr;
  }
}

.cart-items {
  padding: 0;
}

.cart-item {
  display: grid;
  grid-template-columns: 100px 1fr auto auto auto;
  gap: $spacing-md;
  align-items: center;
  padding: $spacing-md;
  border-bottom: 1px solid $border-color;
  position: relative;

  &:last-child {
    border-bottom: none;
  }

  @media (max-width: $breakpoint-mobile) {
    grid-template-columns: 80px 1fr;
    gap: $spacing-sm;
  }
}

.item-image {
  width: 100px;
  height: 140px;
  overflow: hidden;
  border-radius: $border-radius;

  img {
    width: 100%;
    height: 100%;
    object-fit: cover;
  }

  @media (max-width: $breakpoint-mobile) {
    width: 80px;
    height: 112px;
  }
}

.image-placeholder {
  width: 100%;
  height: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
  background: $bg-gray;
  color: $text-muted;
  font-size: 0.875rem;
}

.item-details {
  h3 {
    font-size: 1.1rem;
    margin-bottom: $spacing-xs;
    color: $text-color;
  }

  .item-author {
    color: $text-light;
    font-size: $font-size-small;
    margin-bottom: $spacing-xs;
  }

  .item-price {
    color: $primary-color;
    font-weight: 600;
    font-size: 1.1rem;
  }

  @media (max-width: $breakpoint-mobile) {
    grid-column: 1 / -1;
  }
}

.item-quantity {
  label {
    display: block;
    font-size: $font-size-small;
    color: $text-light;
    margin-bottom: $spacing-xs;
  }

  @media (max-width: $breakpoint-mobile) {
    grid-column: 1 / 2;
  }
}

.quantity-controls {
  display: flex;
  align-items: center;
  gap: $spacing-xs;
}

.btn-quantity {
  width: 30px;
  height: 30px;
  border: 1px solid $border-color;
  background: white;
  border-radius: $border-radius;
  cursor: pointer;
  font-size: 1.2rem;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.2s;

  &:hover:not(:disabled) {
    background: $bg-light;
    border-color: $primary-color;
  }

  &:disabled {
    opacity: 0.5;
    cursor: not-allowed;
  }
}

.quantity-input {
  width: 50px;
  height: 30px;
  text-align: center;
  border: 1px solid $border-color;
  border-radius: $border-radius;
  font-size: 1rem;
}

.item-total {
  text-align: right;

  .total-label {
    font-size: $font-size-small;
    color: $text-light;
    margin-bottom: $spacing-xs;
  }

  .total-price {
    font-size: 1.2rem;
    font-weight: 600;
    color: $primary-color;
  }

  @media (max-width: $breakpoint-mobile) {
    grid-column: 2 / -1;
    text-align: left;
  }
}

.btn-remove {
  position: absolute;
  top: $spacing-sm;
  right: $spacing-sm;
  background: none;
  border: none;
  font-size: 1.5rem;
  color: $text-muted;
  cursor: pointer;
  transition: color 0.2s;

  &:hover {
    color: $error-color;
  }
}

.cart-summary {
  padding: $spacing-lg;
  position: sticky;
  top: 100px;

  h2 {
    font-size: 1.5rem;
    margin-bottom: $spacing-md;
    color: $text-color;
  }

  @media (max-width: $breakpoint-tablet) {
    position: static;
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

.shipping-notice {
  background: $bg-light;
  padding: $spacing-sm;
  border-radius: $border-radius;
  font-size: $font-size-small;
  color: $primary-color;
  text-align: center;
  margin: $spacing-sm 0;
}

.text-success {
  color: $success-color;
  font-weight: 600;
}

.btn-block {
  width: 100%;
  margin-top: $spacing-md;
}
</style>
