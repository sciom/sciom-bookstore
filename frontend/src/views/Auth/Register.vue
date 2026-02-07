<template>
  <div class="auth-page">
    <div class="container py-4">
      <div class="auth-container">
        <div class="auth-card card">
          <h2 class="text-center mb-3">Create Your Account</h2>
          
          <form @submit.prevent="handleRegister">
            <div class="form-group">
              <label class="form-label" for="first_name">First Name</label>
              <input
                type="text"
                id="first_name"
                v-model="form.first_name"
                class="form-input"
                :class="{ error: errors.first_name }"
                placeholder="John"
                required
              />
              <p v-if="errors.first_name" class="form-error">{{ errors.first_name }}</p>
            </div>

            <div class="form-group">
              <label class="form-label" for="last_name">Last Name</label>
              <input
                type="text"
                id="last_name"
                v-model="form.last_name"
                class="form-input"
                :class="{ error: errors.last_name }"
                placeholder="Doe"
                required
              />
              <p v-if="errors.last_name" class="form-error">{{ errors.last_name }}</p>
            </div>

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
                placeholder="At least 6 characters"
                required
              />
              <p v-if="errors.password" class="form-error">{{ errors.password }}</p>
            </div>

            <div class="form-group">
              <label class="form-label" for="confirm_password">Confirm Password</label>
              <input
                type="password"
                id="confirm_password"
                v-model="form.confirm_password"
                class="form-input"
                :class="{ error: errors.confirm_password }"
                placeholder="Re-enter password"
                required
              />
              <p v-if="errors.confirm_password" class="form-error">{{ errors.confirm_password }}</p>
            </div>

            <p v-if="errors.general" class="form-error text-center">{{ errors.general }}</p>

            <button
              type="submit"
              class="btn btn-primary btn-large"
              style="width: 100%"
              :disabled="loading"
            >
              {{ loading ? 'Creating Account...' : 'Register' }}
            </button>
          </form>

          <div class="auth-footer mt-3 text-center">
            <p class="text-muted">
              Already have an account?
              <router-link to="/login">Login here</router-link>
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
import { useAuthStore } from '../../stores/auth'

const router = useRouter()
const authStore = useAuthStore()

const form = reactive({
  first_name: '',
  last_name: '',
  email: '',
  password: '',
  confirm_password: '',
})

const errors = reactive({
  first_name: '',
  last_name: '',
  email: '',
  password: '',
  confirm_password: '',
  general: '',
})

const loading = ref(false)

const validateForm = () => {
  // Reset errors
  Object.keys(errors).forEach(key => errors[key] = '')

  let isValid = true

  if (!form.first_name.trim()) {
    errors.first_name = 'First name is required'
    isValid = false
  }

  if (!form.last_name.trim()) {
    errors.last_name = 'Last name is required'
    isValid = false
  }

  if (!form.email) {
    errors.email = 'Email is required'
    isValid = false
  } else if (!/\S+@\S+\.\S+/.test(form.email)) {
    errors.email = 'Email is invalid'
    isValid = false
  }

  if (!form.password) {
    errors.password = 'Password is required'
    isValid = false
  } else if (form.password.length < 6) {
    errors.password = 'Password must be at least 6 characters'
    isValid = false
  }

  if (!form.confirm_password) {
    errors.confirm_password = 'Please confirm your password'
    isValid = false
  } else if (form.password !== form.confirm_password) {
    errors.confirm_password = 'Passwords do not match'
    isValid = false
  }

  return isValid
}

const handleRegister = async () => {
  if (!validateForm()) return

  loading.value = true
  errors.general = ''

  try {
    const result = await authStore.register({
      first_name: form.first_name.trim(),
      last_name: form.last_name.trim(),
      email: form.email.trim(),
      password: form.password,
    })

    if (result.success) {
      router.push('/')
    } else {
      errors.general = result.error || 'Registration failed'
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
  max-width: 500px;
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
