<template>
  <nav class="navbar">
    <div class="container navbar-content">
      <router-link to="/" class="navbar-brand">
        <h2>SCIOM Bookstore</h2>
      </router-link>

      <button class="navbar-toggle" @click="toggleMenu" v-if="isMobile">
        <span></span>
        <span></span>
        <span></span>
      </button>

      <div class="navbar-menu" :class="{ active: menuOpen }">
        <router-link to="/" class="navbar-link" @click="closeMenu">Home</router-link>
        <router-link to="/books" class="navbar-link" @click="closeMenu">Books</router-link>
        <router-link to="/blog" class="navbar-link" @click="closeMenu">Blog</router-link>

        <div class="navbar-right">
          <router-link to="/cart" class="navbar-link cart-link" @click="closeMenu">
            <span class="cart-icon">🛒</span>
            <span class="cart-count" v-if="cartStore.itemCount > 0">
              {{ cartStore.itemCount }}
            </span>
          </router-link>

          <template v-if="authStore.isAuthenticated">
            <div class="navbar-dropdown">
              <button class="navbar-link dropdown-toggle">
                {{ authStore.user?.first_name || 'Account' }}
              </button>
              <div class="dropdown-menu">
                <router-link to="/profile" class="dropdown-item" @click="closeMenu">
                  Profile
                </router-link>
                <router-link to="/orders" class="dropdown-item" @click="closeMenu">
                  Orders
                </router-link>
                <router-link v-if="authStore.isAdmin" to="/admin" class="dropdown-item" @click="closeMenu">
                  Admin
                </router-link>
                <button class="dropdown-item" @click="handleLogout">Logout</button>
              </div>
            </div>
          </template>
          <template v-else>
            <router-link to="/login" class="btn btn-outline btn-small" @click="closeMenu">
              Login
            </router-link>
          </template>
        </div>
      </div>
    </div>
  </nav>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '../stores/auth'
import { useCartStore } from '../stores/cart'

const router = useRouter()
const authStore = useAuthStore()
const cartStore = useCartStore()

const menuOpen = ref(false)
const isMobile = ref(window.innerWidth < 768)

const toggleMenu = () => {
  menuOpen.value = !menuOpen.value
}

const closeMenu = () => {
  menuOpen.value = false
}

const handleLogout = () => {
  authStore.logout()
  closeMenu()
  router.push('/')
}

const handleResize = () => {
  isMobile.value = window.innerWidth < 768
  if (!isMobile.value) {
    menuOpen.value = false
  }
}

onMounted(() => {
  window.addEventListener('resize', handleResize)
})

onUnmounted(() => {
  window.removeEventListener('resize', handleResize)
})
</script>

<style lang="scss" scoped>
@import '../assets/styles/variables.scss';

.navbar {
  background-color: $bg-color;
  box-shadow: $shadow-sm;
  position: sticky;
  top: 0;
  z-index: 1000;
  height: $header-height;
}

.navbar-content {
  display: flex;
  align-items: center;
  justify-content: space-between;
  height: 100%;
}

.navbar-brand {
  h2 {
    color: $primary-color;
    margin: 0;
    font-size: 1.5rem;
  }
}

.navbar-toggle {
  display: none;
  flex-direction: column;
  gap: 4px;
  background: none;
  padding: 0.5rem;

  span {
    display: block;
    width: 25px;
    height: 3px;
    background-color: $primary-color;
    transition: all $transition-fast;
  }

  @media (max-width: $breakpoint-mobile) {
    display: flex;
  }
}

.navbar-menu {
  display: flex;
  align-items: center;
  gap: $spacing-md;

  @media (max-width: $breakpoint-mobile) {
    position: absolute;
    top: $header-height;
    left: 0;
    right: 0;
    background-color: $bg-color;
    flex-direction: column;
    padding: $spacing-md;
    box-shadow: $shadow-md;
    transform: translateY(-100%);
    opacity: 0;
    visibility: hidden;
    transition: all $transition-base;

    &.active {
      transform: translateY(0);
      opacity: 1;
      visibility: visible;
    }
  }
}

.navbar-link {
  color: $text-color;
  font-weight: 500;
  padding: $spacing-xs $spacing-sm;
  transition: color $transition-fast;

  &:hover {
    color: $primary-color;
  }

  &.router-link-active {
    color: $primary-color;
  }
}

.navbar-right {
  display: flex;
  align-items: center;
  gap: $spacing-md;

  @media (max-width: $breakpoint-mobile) {
    flex-direction: column;
    width: 100%;
  }
}

.cart-link {
  position: relative;
  display: flex;
  align-items: center;
  gap: 0.25rem;
}

.cart-icon {
  font-size: 1.5rem;
}

.cart-count {
  position: absolute;
  top: -5px;
  right: -5px;
  background-color: $error-color;
  color: white;
  font-size: 0.75rem;
  font-weight: bold;
  padding: 2px 6px;
  border-radius: 10px;
  min-width: 20px;
  text-align: center;
}

.navbar-dropdown {
  position: relative;

  &:hover .dropdown-menu {
    display: block;
  }
}

.dropdown-toggle {
  background: none;
  color: $text-color;
  font-weight: 500;
  padding: $spacing-xs $spacing-sm;

  &:hover {
    color: $primary-color;
  }
}

.dropdown-menu {
  display: none;
  position: absolute;
  top: 100%;
  right: 0;
  background-color: $bg-color;
  box-shadow: $shadow-md;
  border-radius: $border-radius;
  min-width: 150px;
  padding: $spacing-xs 0;
  margin-top: $spacing-xs;

  @media (max-width: $breakpoint-mobile) {
    position: static;
    box-shadow: none;
    display: block;
    margin-top: $spacing-sm;
  }
}

.dropdown-item {
  display: block;
  width: 100%;
  text-align: left;
  padding: $spacing-xs $spacing-md;
  color: $text-color;
  background: none;
  border: none;
  transition: background-color $transition-fast;

  &:hover {
    background-color: $bg-gray;
  }
}
</style>
