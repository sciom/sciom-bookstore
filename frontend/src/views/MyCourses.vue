<template>
  <div class="my-courses">
    <div class="container py-4">
      <h1 class="mb-3">My Courses</h1>

      <!-- Loading State -->
      <div v-if="loading" class="text-center py-4">
        <p>Loading your courses...</p>
      </div>

      <!-- Error State -->
      <div v-else-if="error" class="text-center py-4">
        <p class="text-muted">{{ error }}</p>
      </div>

      <!-- Enrollments List -->
      <div v-else-if="enrollments.length > 0">
        <!-- Active Courses -->
        <div v-if="activeEnrollments.length > 0" class="section">
          <h2 class="section-title">In Progress</h2>
          <div class="enrollments-grid">
            <div
              v-for="enrollment in activeEnrollments"
              :key="enrollment.id"
              class="enrollment-card"
            >
              <div class="enrollment-thumbnail">
                <img
                  v-if="enrollment.course_thumbnail"
                  :src="`/uploads/${enrollment.course_thumbnail}`"
                  :alt="enrollment.course_title"
                />
                <div v-else class="thumbnail-placeholder">
                  <span>{{ enrollment.course_title?.charAt(0) || 'C' }}</span>
                </div>
              </div>

              <div class="enrollment-info">
                <h3 class="enrollment-title">{{ enrollment.course_title }}</h3>
                <p class="enrollment-instructor">{{ enrollment.course_instructor }}</p>

                <div class="progress-section">
                  <div class="progress-bar">
                    <div
                      class="progress-fill"
                      :style="{ width: `${getProgressPercent(enrollment)}%` }"
                    ></div>
                  </div>
                  <span class="progress-text">
                    {{ enrollment.completed_modules || 0 }} / {{ enrollment.total_modules || 0 }} modules
                  </span>
                </div>

                <div class="enrollment-actions">
                  <button
                    class="btn btn-primary btn-small"
                    @click="viewCourse(enrollment)"
                  >
                    Continue Learning
                  </button>
                  <button
                    class="btn btn-outline btn-small"
                    @click="showCancelModal(enrollment)"
                  >
                    Cancel
                  </button>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- Completed Courses -->
        <div v-if="completedEnrollments.length > 0" class="section">
          <h2 class="section-title">Completed</h2>
          <div class="enrollments-grid">
            <div
              v-for="enrollment in completedEnrollments"
              :key="enrollment.id"
              class="enrollment-card completed"
            >
              <div class="enrollment-thumbnail">
                <img
                  v-if="enrollment.course_thumbnail"
                  :src="`/uploads/${enrollment.course_thumbnail}`"
                  :alt="enrollment.course_title"
                />
                <div v-else class="thumbnail-placeholder">
                  <span>{{ enrollment.course_title?.charAt(0) || 'C' }}</span>
                </div>
                <div class="completed-badge">Completed</div>
              </div>

              <div class="enrollment-info">
                <h3 class="enrollment-title">{{ enrollment.course_title }}</h3>
                <p class="enrollment-instructor">{{ enrollment.course_instructor }}</p>

                <p class="completed-date">
                  Completed on {{ formatDate(enrollment.completed_at) }}
                </p>

                <div class="enrollment-actions">
                  <button
                    class="btn btn-outline btn-small"
                    @click="viewCourse(enrollment)"
                  >
                    Review Course
                  </button>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- Empty State -->
      <div v-else class="empty-state text-center py-4">
        <p class="text-muted mb-3">You haven't enrolled in any courses yet.</p>
        <router-link to="/courses" class="btn btn-primary">
          Browse Courses
        </router-link>
      </div>

      <!-- Course Progress Modal -->
      <div v-if="selectedEnrollment" class="modal-overlay" @click.self="closeProgressModal">
        <div class="modal-content">
          <div class="modal-header">
            <h3>{{ selectedEnrollment.course_title }}</h3>
            <button class="modal-close" @click="closeProgressModal">&times;</button>
          </div>

          <div class="modal-body">
            <div v-if="selectedCourse" class="curriculum-progress">
              <div
                v-for="(module, index) in selectedCourse.curriculum"
                :key="index"
                class="module-item"
              >
                <label class="module-checkbox">
                  <input
                    type="checkbox"
                    :checked="isModuleCompleted(index)"
                    @change="toggleModuleComplete(index, $event.target.checked)"
                  />
                  <span class="checkmark"></span>
                </label>
                <div class="module-info">
                  <span class="module-title">{{ module.title }}</span>
                  <span class="module-duration">{{ formatDuration(module.duration_minutes) }}</span>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- Cancel Confirmation Modal -->
      <div v-if="cancelModalEnrollment" class="modal-overlay" @click.self="closeCancelModal">
        <div class="modal-content modal-small">
          <div class="modal-header">
            <h3>Cancel Enrollment</h3>
            <button class="modal-close" @click="closeCancelModal">&times;</button>
          </div>

          <div class="modal-body">
            <p>Are you sure you want to cancel your enrollment in "{{ cancelModalEnrollment.course_title }}"?</p>
            <p class="text-muted">This action cannot be undone.</p>
          </div>

          <div class="modal-footer">
            <button class="btn btn-outline" @click="closeCancelModal">Keep Enrolled</button>
            <button class="btn btn-danger" @click="confirmCancel">Cancel Enrollment</button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useEnrollmentsStore } from '../stores/enrollments'
import { useCoursesStore } from '../stores/courses'

const router = useRouter()
const enrollmentsStore = useEnrollmentsStore()
const coursesStore = useCoursesStore()

const loading = ref(true)
const error = ref(null)
const selectedEnrollment = ref(null)
const selectedCourse = ref(null)
const cancelModalEnrollment = ref(null)

const enrollments = computed(() => enrollmentsStore.enrollments)
const activeEnrollments = computed(() => enrollmentsStore.activeEnrollments)
const completedEnrollments = computed(() => enrollmentsStore.completedEnrollments)

const getProgressPercent = (enrollment) => {
  if (!enrollment.total_modules) return 0
  return Math.round((enrollment.completed_modules / enrollment.total_modules) * 100)
}

const formatDate = (dateStr) => {
  if (!dateStr) return ''
  return new Date(dateStr).toLocaleDateString('en-US', {
    year: 'numeric',
    month: 'long',
    day: 'numeric',
  })
}

const formatDuration = (minutes) => {
  if (minutes < 60) return `${minutes} min`
  const hours = Math.floor(minutes / 60)
  const mins = minutes % 60
  if (mins === 0) return `${hours}h`
  return `${hours}h ${mins}m`
}

const viewCourse = async (enrollment) => {
  selectedEnrollment.value = enrollment
  try {
    selectedCourse.value = await coursesStore.fetchCourse(enrollment.course_id)
  } catch (err) {
    error.value = 'Failed to load course details.'
  }
}

const closeProgressModal = () => {
  selectedEnrollment.value = null
  selectedCourse.value = null
}

const isModuleCompleted = (index) => {
  if (!selectedEnrollment.value) return false
  return selectedEnrollment.value.progress?.[String(index)] === true
}

const toggleModuleComplete = async (moduleIndex, completed) => {
  if (!selectedEnrollment.value) return

  const result = await enrollmentsStore.updateProgress(
    selectedEnrollment.value.id,
    moduleIndex,
    completed
  )

  if (result.success) {
    selectedEnrollment.value = result.data
  }
}

const showCancelModal = (enrollment) => {
  cancelModalEnrollment.value = enrollment
}

const closeCancelModal = () => {
  cancelModalEnrollment.value = null
}

const confirmCancel = async () => {
  if (!cancelModalEnrollment.value) return

  const result = await enrollmentsStore.cancelEnrollment(cancelModalEnrollment.value.id)

  if (result.success) {
    closeCancelModal()
  } else {
    error.value = result.error
  }
}

onMounted(async () => {
  try {
    await enrollmentsStore.fetchEnrollments()
  } catch (err) {
    error.value = 'Failed to load your courses.'
  } finally {
    loading.value = false
  }
})
</script>

<style lang="scss" scoped>
@import '../assets/styles/variables.scss';

.section {
  margin-bottom: $spacing-xl;
}

.section-title {
  font-size: 1.25rem;
  margin-bottom: $spacing-md;
  color: $text-color;
}

.enrollments-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(350px, 1fr));
  gap: $spacing-lg;

  @media (max-width: $breakpoint-mobile) {
    grid-template-columns: 1fr;
  }
}

.enrollment-card {
  display: flex;
  gap: $spacing-md;
  background-color: $bg-color;
  border-radius: $border-radius-lg;
  padding: $spacing-md;
  box-shadow: $shadow-sm;
  transition: box-shadow $transition-base;

  &:hover {
    box-shadow: $shadow-md;
  }

  &.completed {
    opacity: 0.9;
  }
}

.enrollment-thumbnail {
  width: 120px;
  height: 90px;
  flex-shrink: 0;
  border-radius: $border-radius;
  overflow: hidden;
  position: relative;

  img {
    width: 100%;
    height: 100%;
    object-fit: cover;
  }

  .thumbnail-placeholder {
    width: 100%;
    height: 100%;
    display: flex;
    align-items: center;
    justify-content: center;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
    font-size: 2rem;
    font-weight: bold;
  }

  .completed-badge {
    position: absolute;
    bottom: 0;
    left: 0;
    right: 0;
    background-color: $success-color;
    color: white;
    text-align: center;
    font-size: $font-size-small;
    padding: 2px;
  }
}

.enrollment-info {
  flex: 1;
  display: flex;
  flex-direction: column;
}

.enrollment-title {
  font-size: 1rem;
  margin-bottom: 4px;
  color: $text-color;
}

.enrollment-instructor {
  font-size: $font-size-small;
  color: $text-muted;
  margin-bottom: $spacing-sm;
}

.progress-section {
  margin-bottom: $spacing-sm;
}

.progress-bar {
  height: 6px;
  background-color: $bg-gray;
  border-radius: 3px;
  overflow: hidden;
  margin-bottom: 4px;
}

.progress-fill {
  height: 100%;
  background-color: $primary-color;
  border-radius: 3px;
  transition: width $transition-base;
}

.progress-text {
  font-size: $font-size-small;
  color: $text-muted;
}

.completed-date {
  font-size: $font-size-small;
  color: $success-color;
  margin-bottom: $spacing-sm;
}

.enrollment-actions {
  display: flex;
  gap: $spacing-sm;
  margin-top: auto;
}

// Modal styles
.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background-color: rgba(0, 0, 0, 0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
}

.modal-content {
  background-color: $bg-color;
  border-radius: $border-radius-lg;
  max-width: 600px;
  width: 90%;
  max-height: 80vh;
  overflow: hidden;
  display: flex;
  flex-direction: column;

  &.modal-small {
    max-width: 400px;
  }
}

.modal-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: $spacing-md;
  border-bottom: 1px solid $border-color;

  h3 {
    margin: 0;
    font-size: 1.25rem;
  }
}

.modal-close {
  background: none;
  border: none;
  font-size: 1.5rem;
  color: $text-muted;
  cursor: pointer;
  padding: 0;
  line-height: 1;

  &:hover {
    color: $text-color;
  }
}

.modal-body {
  padding: $spacing-md;
  overflow-y: auto;
}

.modal-footer {
  display: flex;
  gap: $spacing-sm;
  justify-content: flex-end;
  padding: $spacing-md;
  border-top: 1px solid $border-color;
}

.curriculum-progress {
  display: flex;
  flex-direction: column;
  gap: $spacing-sm;
}

.module-item {
  display: flex;
  align-items: center;
  gap: $spacing-md;
  padding: $spacing-sm;
  background-color: $bg-gray;
  border-radius: $border-radius;
}

.module-checkbox {
  position: relative;
  display: flex;
  align-items: center;
  cursor: pointer;

  input {
    position: absolute;
    opacity: 0;
    cursor: pointer;
  }

  .checkmark {
    width: 24px;
    height: 24px;
    border: 2px solid $border-color;
    border-radius: 4px;
    display: flex;
    align-items: center;
    justify-content: center;
    transition: all $transition-fast;

    &::after {
      content: '✓';
      color: white;
      font-weight: bold;
      opacity: 0;
    }
  }

  input:checked + .checkmark {
    background-color: $success-color;
    border-color: $success-color;

    &::after {
      opacity: 1;
    }
  }
}

.module-info {
  flex: 1;
  display: flex;
  justify-content: space-between;
  align-items: center;

  .module-title {
    font-weight: 500;
  }

  .module-duration {
    font-size: $font-size-small;
    color: $text-muted;
  }
}

.btn-danger {
  background-color: $error-color;
  color: white;

  &:hover {
    background-color: darken($error-color, 10%);
  }
}

.empty-state {
  padding: $spacing-xl;
}
</style>
