import { defineStore } from 'pinia'
import { ref, computed } from 'vue'

export const useCartStore = defineStore('cart', () => {
  const items = ref([])

  // Load cart from localStorage on init
  const savedCart = localStorage.getItem('cart')
  if (savedCart) {
    try {
      items.value = JSON.parse(savedCart)
    } catch (e) {
      console.error('Failed to load cart:', e)
    }
  }

  const itemCount = computed(() => 
    items.value.reduce((total, item) => total + item.quantity, 0)
  )

  const subtotal = computed(() =>
    items.value.reduce((total, item) => total + item.price * item.quantity, 0)
  )

  const tax = computed(() => subtotal.value * 0.05) // 5% VAT (Croatia reduced rate for books)

  const shipping = computed(() => (subtotal.value > 50 ? 0 : 5)) // Free shipping over 50 EUR

  const total = computed(() => subtotal.value + tax.value + shipping.value)

  function addItem(book, quantity = 1) {
    const existingItem = items.value.find((item) => item.id === book.id)

    if (existingItem) {
      existingItem.quantity += quantity
    } else {
      items.value.push({
        id: book.id,
        title: book.title,
        author: book.author,
        price: book.price,
        cover_image: book.cover_image,
        quantity,
      })
    }

    saveCart()
  }

  function removeItem(bookId) {
    items.value = items.value.filter((item) => item.id !== bookId)
    saveCart()
  }

  function updateQuantity(bookId, quantity) {
    const item = items.value.find((item) => item.id === bookId)
    if (item) {
      item.quantity = Math.max(1, quantity)
      saveCart()
    }
  }

  function clearCart() {
    items.value = []
    saveCart()
  }

  function saveCart() {
    localStorage.setItem('cart', JSON.stringify(items.value))
  }

  return {
    items,
    itemCount,
    subtotal,
    tax,
    shipping,
    total,
    addItem,
    removeItem,
    updateQuantity,
    clearCart,
  }
})
