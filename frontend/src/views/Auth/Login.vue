<template>
  <div class="auth-page">
    <div class="container py-4">
      <div class="auth-container">
        <div class="auth-card card">
          <h2 class="text-center mb-3">Login to Your Account</h2>
          
          <form @submit.prevent="handleLogin">
            <div class="form-group">
              <label class="form-label" for="email">Email</label>
              <input
                type="email"
                id="email"
                v-model="form.email"
                class="form-input"
                :class="{ error: errors.email }"
                placeholder="your@email.com"
                required
              />
              <p v-if="errors.email" class="form-error">{{ errors.email }}</p>
            </div>

            <div class="form-group">
              <label class="form-label" for="password">Password</label>
              <input
                type="password"
                id="password"
                v-model="form.password"
                class="form-input"
                :class="{ error: errors.password }"
                placeholder="Enter your password"
                required
              />
              <p v-if="errors.password" class="form-error">{{ errors.password }}</p>
            </div>

            <p v-if="errors.general" class="form-error text-center">{{ errors.general }}</p>

            <button
              type="submit"
              class="btn btn-primary btn-large"
              style="width: 100%"
              :disabled="loading"
            >
              {{ loading ? 'Logging in...' : 'Login' }}
            </button>
          </form>

          <div class="auth-footer mt-3 text-center">
            <p class="text-muted">
              Don't have an account?
              <router-link to="/register">Register here</router-link>
            </p>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useAuthStore } from '../../stores/auth'

const router = useRouter()
const route = useRoute()
const authStore = useAuthStore()

const form = reactive({
  email: '',
  password: '',
})

const errors = reactive({
  email: '',
  password: '',
  general: '',
})

const loading = ref(false)

const validateForm = () => {
  errors.email = ''
  errors.password = ''
  errors.general = ''

  let isValid = true

  if (!form.email) {
    errors.email = 'Email is required'
    isValid = false
  }

  if (!form.password) {
    errors.password = 'Password is required'
    isValid = false
  }

  return isValid
}

const handleLogin = async () => {
  if (!validateForm()) return

  loading.value = true
  errors.general = ''

  try {
    const result = await authStore.login(form.email, form.password)

    if (result.success) {
      // Redirect to intended page or home
      const redirect = route.query.redirect || '/'
      router.push(redirect)
    } else {
      errors.general = result.error || 'Login failed'
    }
  } catch (error) {
    errors.general = 'An error occurred. Please try again.'
  } finally {
    loading.value = false
  }
}
</script>

<style lang="scss" scoped>
@import '../../assets/styles/variables.scss';

.auth-page {
  min-height: calc(100vh - #{$header-height} - 200px);
  display: flex;
  align-items: center;
  background-color: $bg-light;
}

.auth-container {
  max-width: 450px;
  margin: 0 auto;
}

.auth-card {
  padding: $spacing-xl;

  h2 {
    color: $primary-color;
  }
}

.auth-footer {
  border-top: 1px solid $border-color;
  padding-top: $spacing-md;

  p {
    margin: 0;
  }

  a {
    font-weight: 500;
  }
}
</style>
