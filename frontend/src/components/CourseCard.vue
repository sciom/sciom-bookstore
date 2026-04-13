<template>
  <div class="course-card" @click="goToCourse">
    <div class="course-thumbnail">
      <img
        v-if="course.thumbnail"
        :src="`/uploads/${course.thumbnail}`"
        :alt="course.title"
      />
      <div v-else class="course-thumbnail-placeholder">
        <span>No Image</span>
      </div>
      <span class="course-level" :class="course.level">{{ course.level }}</span>
    </div>

    <div class="course-info">
      <span class="course-category">{{ course.category }}</span>
      <h3 class="course-title">{{ course.title }}</h3>
      <p class="course-instructor">{{ course.instructor }}</p>

      <div class="course-meta">
        <span class="course-duration">{{ course.duration_hours }}h</span>
        <span class="course-modules">{{ course.curriculum?.length || 0 }} modules</span>
      </div>

      <div class="course-rating" v-if="course.rating_count > 0">
        <span class="stars">{{ '★'.repeat(Math.round(course.rating_avg)) }}{{ '☆'.repeat(5 - Math.round(course.rating_avg)) }}</span>
        <span class="rating-text">({{ course.rating_count }})</span>
      </div>

      <div class="course-footer">
        <span class="course-price">{{ course.price.toFixed(2) }} {{ course.currency }}</span>
        <button
          class="btn btn-primary btn-small"
          @click.stop="handleEnroll"
        >
          View Course
        </button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { useRouter } from 'vue-router'

const props = defineProps({
  course: {
    type: Object,
    required: true,
  },
})

const router = useRouter()

const goToCourse = () => {
  router.push(`/courses/${props.course.id}`)
}

const handleEnroll = () => {
  router.push(`/courses/${props.course.id}`)
}
</script>

<style lang="scss" scoped>
@import '../assets/styles/variables.scss';

.course-card {
  background-color: $bg-color;
  border-radius: $border-radius-lg;
  overflow: hidden;
  box-shadow: $shadow-sm;
  transition: all $transition-base;
  cursor: pointer;
  display: flex;
  flex-direction: column;
  height: 100%;

  &:hover {
    box-shadow: $shadow-lg;
    transform: translateY(-4px);
  }
}

.course-thumbnail {
  width: 100%;
  height: 200px;
  overflow: hidden;
  background-color: $bg-gray;
  position: relative;

  img {
    width: 100%;
    height: 100%;
    object-fit: cover;
  }
}

.course-thumbnail-placeholder {
  width: 100%;
  height: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  font-weight: 500;
}

.course-level {
  position: absolute;
  top: $spacing-sm;
  right: $spacing-sm;
  padding: 2px 8px;
  border-radius: $border-radius;
  font-size: $font-size-small;
  font-weight: 500;
  text-transform: capitalize;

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

.course-info {
  padding: $spacing-md;
  display: flex;
  flex-direction: column;
  flex: 1;
}

.course-category {
  font-size: $font-size-small;
  color: $primary-color;
  font-weight: 500;
  margin-bottom: $spacing-xs;
}

.course-title {
  font-size: 1.1rem;
  margin-bottom: $spacing-xs;
  color: $text-color;
  overflow: hidden;
  text-overflow: ellipsis;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
}

.course-instructor {
  color: $text-light;
  font-size: $font-size-small;
  margin-bottom: $spacing-sm;
}

.course-meta {
  display: flex;
  gap: $spacing-md;
  font-size: $font-size-small;
  color: $text-muted;
  margin-bottom: $spacing-sm;

  span {
    display: flex;
    align-items: center;
    gap: 4px;
  }
}

.course-rating {
  display: flex;
  align-items: center;
  gap: $spacing-xs;
  margin-bottom: $spacing-sm;

  .stars {
    color: $warning-color;
    font-size: 1rem;
  }

  .rating-text {
    color: $text-muted;
    font-size: $font-size-small;
  }
}

.course-footer {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-top: auto;
  padding-top: $spacing-sm;
}

.course-price {
  font-size: 1.25rem;
  font-weight: 600;
  color: $primary-color;
}
</style>
