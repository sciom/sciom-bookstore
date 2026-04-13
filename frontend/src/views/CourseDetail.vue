<template>
  <div class="course-detail">
    <div class="container py-4">
      <!-- Loading State -->
      <div v-if="loading" class="text-center py-4">
        <p>Loading course...</p>
      </div>

      <!-- Error State -->
      <div v-else-if="error" class="text-center py-4">
        <p class="text-muted">{{ error }}</p>
        <router-link to="/courses" class="btn btn-primary mt-2">Back to Courses</router-link>
      </div>

      <!-- Course Content -->
      <div v-else-if="course" class="course-content">
        <div class="course-header">
          <div class="course-header-info">
            <span class="course-category">{{ course.category }}</span>
            <h1 class="course-title">{{ course.title }}</h1>
            <p class="course-instructor">by {{ course.instructor }}</p>

            <div class="course-meta">
              <span class="meta-item">
                <strong>{{ course.duration_hours }}</strong> hours
              </span>
              <span class="meta-item">
                <strong>{{ course.curriculum?.length || 0 }}</strong> modules
              </span>
              <span class="meta-item level" :class="course.level">
                {{ course.level }}
              </span>
              <span class="meta-item" v-if="course.rating_count > 0">
                <span class="stars">{{ '★'.repeat(Math.round(course.rating_avg)) }}</span>
                {{ course.rating_avg.toFixed(1) }} ({{ course.rating_count }} reviews)
              </span>
            </div>

            <p class="course-description">{{ course.description }}</p>

            <div class="course-actions">
              <div class="course-price">
                {{ course.price.toFixed(2) }} {{ course.currency }}
              </div>

              <template v-if="isAuthenticated">
                <button
                  v-if="!isEnrolled"
                  class="btn btn-primary btn-large"
                  @click="handleEnroll"
                  :disabled="enrolling"
                >
                  {{ enrolling ? 'Enrolling...' : 'Enroll Now' }}
                </button>
                <router-link
                  v-else
                  to="/my-courses"
                  class="btn btn-success btn-large"
                >
                  Go to My Courses
                </router-link>
              </template>
              <router-link
                v-else
                :to="{ name: 'Login', query: { redirect: `/courses/${course.id}` } }"
                class="btn btn-primary btn-large"
              >
                Login to Enroll
              </router-link>
            </div>
          </div>

          <div class="course-header-image">
            <img
              v-if="course.thumbnail"
              :src="`/uploads/${course.thumbnail}`"
              :alt="course.title"
            />
            <div v-else class="thumbnail-placeholder">
              <span>{{ course.title.charAt(0) }}</span>
            </div>
          </div>
        </div>

        <!-- Curriculum Section -->
        <div class="curriculum-section" v-if="course.curriculum?.length > 0">
          <h2>Course Curriculum</h2>
          <div class="curriculum-list">
            <div
              v-for="(module, index) in course.curriculum"
              :key="index"
              class="curriculum-item"
            >
              <div class="module-number">{{ index + 1 }}</div>
              <div class="module-info">
                <h3 class="module-title">{{ module.title }}</h3>
                <p class="module-description">{{ module.description }}</p>
              </div>
              <div class="module-duration">
                {{ formatDuration(module.duration_minutes) }}
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useCoursesStore } from '../stores/courses'
import { useEnrollmentsStore } from '../stores/enrollments'
import { useAuthStore } from '../stores/auth'

const route = useRoute()
const router = useRouter()
const coursesStore = useCoursesStore()
const enrollmentsStore = useEnrollmentsStore()
const authStore = useAuthStore()

const course = ref(null)
const loading = ref(true)
const error = ref(null)
const enrolling = ref(false)

const isAuthenticated = computed(() => authStore.isAuthenticated)
const isEnrolled = computed(() => {
  if (!course.value) return false
  return enrollmentsStore.isEnrolled(course.value.id)
})

const formatDuration = (minutes) => {
  if (minutes < 60) return `${minutes} min`
  const hours = Math.floor(minutes / 60)
  const mins = minutes % 60
  if (mins === 0) return `${hours}h`
  return `${hours}h ${mins}m`
}

const handleEnroll = async () => {
  if (!course.value) return

  enrolling.value = true
  const result = await enrollmentsStore.enroll(course.value.id)
  enrolling.value = false

  if (result.success) {
    router.push('/my-courses')
  } else {
    error.value = result.error
  }
}

onMounted(async () => {
  try {
    const courseId = route.params.id
    course.value = await coursesStore.fetchCourse(courseId)

    // Load enrollments if authenticated
    if (isAuthenticated.value) {
      await enrollmentsStore.fetchEnrollments()
    }
  } catch (err) {
    error.value = 'Failed to load course details.'
  } finally {
    loading.value = false
  }
})
</script>

<style lang="scss" scoped>
@import '../assets/styles/variables.scss';

.course-content {
  max-width: 1000px;
  margin: 0 auto;
}

.course-header {
  display: grid;
  grid-template-columns: 1fr 400px;
  gap: $spacing-xl;
  margin-bottom: $spacing-xl;

  @media (max-width: $breakpoint-tablet) {
    grid-template-columns: 1fr;
  }
}

.course-header-info {
  .course-category {
    display: inline-block;
    background-color: rgba($primary-color, 0.1);
    color: $primary-color;
    padding: 4px 12px;
    border-radius: $border-radius;
    font-size: $font-size-small;
    font-weight: 500;
    margin-bottom: $spacing-sm;
  }

  .course-title {
    font-size: 2rem;
    margin-bottom: $spacing-xs;
    color: $text-color;
  }

  .course-instructor {
    font-size: 1.1rem;
    color: $text-light;
    margin-bottom: $spacing-md;
  }
}

.course-meta {
  display: flex;
  flex-wrap: wrap;
  gap: $spacing-md;
  margin-bottom: $spacing-md;

  .meta-item {
    display: flex;
    align-items: center;
    gap: 4px;
    color: $text-muted;
    font-size: 0.95rem;

    &.level {
      padding: 2px 10px;
      border-radius: $border-radius;
      text-transform: capitalize;
      font-weight: 500;

      &.beginner {
        background-color: $success-color;
        color: white;
      }

      &.intermediate {
        background-color: $warning-color;
        color: white;
      }

      &.advanced {
        background-color: $error-color;
        color: white;
      }
    }

    .stars {
      color: $warning-color;
    }
  }
}

.course-description {
  font-size: 1rem;
  line-height: 1.7;
  color: $text-color;
  margin-bottom: $spacing-lg;
}

.course-actions {
  display: flex;
  align-items: center;
  gap: $spacing-lg;

  .course-price {
    font-size: 1.75rem;
    font-weight: 700;
    color: $primary-color;
  }
}

.course-header-image {
  img {
    width: 100%;
    border-radius: $border-radius-lg;
    box-shadow: $shadow-md;
  }

  .thumbnail-placeholder {
    width: 100%;
    aspect-ratio: 16/9;
    display: flex;
    align-items: center;
    justify-content: center;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    border-radius: $border-radius-lg;
    color: white;
    font-size: 4rem;
    font-weight: bold;
  }
}

.curriculum-section {
  h2 {
    font-size: 1.5rem;
    margin-bottom: $spacing-lg;
    color: $text-color;
  }
}

.curriculum-list {
  display: flex;
  flex-direction: column;
  gap: $spacing-sm;
}

.curriculum-item {
  display: flex;
  align-items: flex-start;
  gap: $spacing-md;
  padding: $spacing-md;
  background-color: $bg-gray;
  border-radius: $border-radius;
  transition: background-color $transition-fast;

  &:hover {
    background-color: darken($bg-gray, 3%);
  }
}

.module-number {
  width: 40px;
  height: 40px;
  display: flex;
  align-items: center;
  justify-content: center;
  background-color: $primary-color;
  color: white;
  border-radius: 50%;
  font-weight: 600;
  flex-shrink: 0;
}

.module-info {
  flex: 1;

  .module-title {
    font-size: 1rem;
    font-weight: 600;
    margin-bottom: 4px;
    color: $text-color;
  }

  .module-description {
    font-size: $font-size-small;
    color: $text-muted;
    margin: 0;
  }
}

.module-duration {
  font-size: $font-size-small;
  color: $text-light;
  white-space: nowrap;
}

.btn-large {
  padding: $spacing-sm $spacing-xl;
  font-size: 1.1rem;
}

.btn-success {
  background-color: $success-color;
  color: white;

  &:hover {
    background-color: darken($success-color, 10%);
  }
}
</style>
