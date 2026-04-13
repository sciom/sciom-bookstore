<template>
  <div class="event-card" @click="goToEvent">
    <div class="event-thumbnail">
      <img 
        v-if="event.thumbnail_url" 
        :src="`http://localhost:8000${event.thumbnail_url}`" 
        :alt="event.title"
      />
      <div v-else class="event-thumbnail-placeholder">
        <span>No Image</span>
      </div>
      
      <div class="event-badges">
        <span class="badge badge-type" :class="`badge-${event.type}`">
          {{ formatType(event.type) }}
        </span>
        <span class="badge badge-format" :class="`badge-${event.format}`">
          {{ formatFormat(event.format) }}
        </span>
      </div>
    </div>

    <div class="event-info">
      <h3 class="event-title">{{ event.title }}</h3>
      <p class="event-instructor">{{ event.instructor }}</p>
      
      <div class="event-details">
        <div class="detail-item">
          <span class="icon">📅</span>
          <span>{{ formatDate(event.start_datetime) }}</span>
        </div>
        <div class="detail-item">
          <span class="icon">🕒</span>
          <span>{{ formatTime(event.start_datetime) }} ({{ event.duration_minutes }}min)</span>
        </div>
        <div class="detail-item">
          <span class="icon">👥</span>
          <span>{{ event.attendees?.length || 0 }} / {{ event.max_attendees }}</span>
        </div>
      </div>

      <div class="event-footer">
        <span class="event-price">€{{ event.price.toFixed(2) }}</span>
        <button 
          class="btn btn-primary btn-small"
          @click.stop="handleRegister"
          :disabled="isFull || isPast"
        >
          {{ buttonText }}
        </button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '../stores/auth'

const props = defineProps({
  event: {
    type: Object,
    required: true
  }
})

const router = useRouter()
const authStore = useAuthStore()

const isFull = computed(() => {
  const attendeeCount = props.event.attendees?.length || 0
  return attendeeCount >= props.event.max_attendees
})

const isPast = computed(() => {
  return new Date(props.event.start_datetime) < new Date()
})

const buttonText = computed(() => {
  if (isPast.value) return 'Event Passed'
  if (isFull.value) return 'Full'
  return 'Register'
})

const formatType = (type) => {
  return type.charAt(0).toUpperCase() + type.slice(1)
}

const formatFormat = (format) => {
  return format.charAt(0).toUpperCase() + format.slice(1)
}

const formatDate = (datetime) => {
  const date = new Date(datetime)
  return date.toLocaleDateString('en-US', { 
    month: 'short', 
    day: 'numeric', 
    year: 'numeric' 
  })
}

const formatTime = (datetime) => {
  const date = new Date(datetime)
  return date.toLocaleTimeString('en-US', { 
    hour: '2-digit', 
    minute: '2-digit' 
  })
}

const goToEvent = () => {
  // Navigate to courses filtered by the event's category
  router.push({
    path: '/courses',
    query: { category: props.event.category }
  })
}

const handleRegister = () => {
  if (!authStore.isAuthenticated) {
    router.push('/login')
    return
  }
  
  // For now, show alert. Later we'll implement the registration API call
  alert('Event registration coming soon!')
}
</script>

<style lang="scss" scoped>
@import '../assets/styles/variables.scss';

.event-card {
  background-color: $bg-color;
  border-radius: $border-radius-lg;
  overflow: hidden;
  box-shadow: $shadow-sm;
  transition: all 0.5s ease-in-out;
  cursor: pointer;
  display: flex;
  flex-direction: column;
  height: 100%;

  &:hover {
    box-shadow: $shadow-md;
    transform: translateY(-4px);
  }
}

.event-thumbnail {
  position: relative;
  width: 100%;
  height: 200px;
  overflow: hidden;
  background-color: $bg-gray;

  img {
    width: 100%;
    height: 100%;
    object-fit: cover;
  }
}

.event-thumbnail-placeholder {
  width: 100%;
  height: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, $bg-gray 0%, $border-color 100%);
  color: $text-muted;
  font-weight: 500;
}

.event-badges {
  position: absolute;
  top: $spacing-sm;
  left: $spacing-sm;
  display: flex;
  gap: $spacing-xs;
}

.badge {
  padding: 4px 10px;
  border-radius: 50px;
  font-size: 12px;
  font-weight: 500;
  color: white;
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

.badge-type {
  &.badge-workshop {
    background-color: $primary-color;
  }
  &.badge-webinar {
    background-color: #3b82f6;
  }
  &.badge-masterclass {
    background-color: #8b5cf6;
  }
  &.badge-seminar {
    background-color: $warning-color;
  }
  &.badge-conference {
    background-color: #ef4444;
  }
}

.badge-format {
  &.badge-online {
    background-color: #10b981;
  }
  &.badge-live {
    background-color: #f59e0b;
  }
  &.badge-hybrid {
    background-color: #06b6d4;
  }
}

.event-info {
  padding: $spacing-md;
  display: flex;
  flex-direction: column;
  flex: 1;
}

.event-title {
  font-size: 16px;
  font-weight: 600;
  margin-bottom: $spacing-xs;
  color: #555;
  overflow: hidden;
  text-overflow: ellipsis;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  letter-spacing: 0;
  line-height: 1.4;
  
  &:hover {
    color: $primary-color;
  }
}

.event-instructor {
  color: $text-light;
  font-size: $font-size-small;
  margin-bottom: $spacing-sm;
}

.event-details {
  display: flex;
  flex-direction: column;
  gap: $spacing-xs;
  margin-bottom: $spacing-sm;
}

.detail-item {
  display: flex;
  align-items: center;
  gap: $spacing-xs;
  font-size: $font-size-small;
  color: $text-light;

  .icon {
    font-size: 1rem;
  }
}

.event-footer {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-top: auto;
  padding-top: $spacing-sm;
  border-top: 1px solid $border-color;
}

.event-price {
  font-size: 1.25rem;
  font-weight: 600;
  color: $primary-color;
}
</style>
