<template>
  <nav class="navbar">
    <div class="container navbar-content">
      <router-link to="/" class="navbar-brand">
        <h1>SCIOM Learning Center</h1>
      </router-link>

      <button class="navbar-toggle" @click="toggleMenu" v-if="isMobile">
        <span></span>
        <span></span>
        <span></span>
      </button>

      <div class="navbar-menu" :class="{ active: menuOpen }">
        <router-link to="/" class="navbar-link" @click="closeMenu">Home</router-link>
        <router-link to="/books" class="navbar-link" @click="closeMenu">Books</router-link>
        <router-link to="/courses" class="navbar-link" @click="closeMenu">Courses</router-link>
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
                <router-link to="/my-courses" class="dropdown-item" @click="closeMenu">
                  My Courses
                </router-link>
                <router-link v-if="authStore.isAdmin" to="/admin" class="dropdown-item" @click="closeMenu">
                  Admin
                </router-link>
                <router-link v-if="authStore.isOrderManager" to="/order-processing" class="dropdown-item" @click="closeMenu">
                  Order Processing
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
  box-shadow: 0 3px 7px rgba(0, 0, 0, 0.1);
  position: sticky;
  top: 0;
  z-index: 1000;
  padding: 20px 0;
  transition: all 0.5s ease;
}

.navbar-content {
  display: flex;
  align-items: center;
  justify-content: space-between;
  height: 100%;
}

.navbar-brand {
  h1 {
    color: $text-color;
    margin: 0;
    font-size: 28px;
    font-family: $font-family-brand;
    font-weight: 600;
    letter-spacing: 1px;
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
    top: 100%;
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
  color: #222;
  font-family: $font-family-heading;
  font-size: 15px;
  font-weight: 400;
  padding: 10px 0 10px 30px;
  transition: color 0.3s;
  letter-spacing: 0;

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
  background-color: $primary-color;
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
    opacity: 1;
    visibility: visible;
    transform: translateY(0);
  }
}

.dropdown-toggle {
  background: none;
  color: #222;
  font-family: $font-family-heading;
  font-size: 15px;
  font-weight: 400;
  padding: 10px 0 10px 30px;
  letter-spacing: 0;
  cursor: pointer;

  &:hover {
    color: $primary-color;
  }
}

.dropdown-menu {
  display: block;
  opacity: 0;
  visibility: hidden;
  position: absolute;
  top: calc(100% + 5px);
  right: 0;
  background-color: $bg-color;
  box-shadow: 0px 0px 30px rgba(127, 137, 161, 0.25);
  border-radius: $border-radius;
  min-width: 200px;
  padding: 10px 0;
  transform: translateY(-10px);
  transition: all 0.2s ease;
  
  // Add padding to top to bridge the gap between button and menu
  &::before {
    content: '';
    position: absolute;
    top: -10px;
    left: 0;
    right: 0;
    height: 10px;
    background: transparent;
  }

  @media (max-width: $breakpoint-mobile) {
    position: static;
    box-shadow: none;
    display: block;
    opacity: 1;
    visibility: visible;
    transform: none;
    margin-top: $spacing-sm;
    
    &::before {
      display: none;
    }
  }
}

.dropdown-item {
  display: block;
  width: 100%;
  text-align: left;
  padding: 10px 20px;
  color: #222;
  background: none;
  border: none;
  font-family: $font-family-heading;
  font-size: 15px;
  letter-spacing: 0;
  transition: color 0.3s;

  &:hover {
    color: $primary-color;
  }
}
</style>
