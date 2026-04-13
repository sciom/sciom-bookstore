<template>
  <div class="event-management">
    <AdminNav />
    <div class="container py-4">
      <div class="header">
        <h1>Event Management</h1>
        <button class="btn btn-primary" @click="showAddModal = true">
          ➕ Add New Event
        </button>
      </div>

      <!-- Filters -->
      <div class="filters">
        <input
          type="text"
          v-model="searchQuery"
          placeholder="Search events..."
          class="form-input"
          @input="debouncedSearch"
        />
        <select v-model="typeFilter" @change="fetchEvents" class="form-input">
          <option value="">All Types</option>
          <option value="workshop">Workshop</option>
          <option value="webinar">Webinar</option>
          <option value="masterclass">Masterclass</option>
          <option value="seminar">Seminar</option>
          <option value="conference">Conference</option>
        </select>
        <select v-model="formatFilter" @change="fetchEvents" class="form-input">
          <option value="">All Formats</option>
          <option value="online">Online</option>
          <option value="live">Live</option>
          <option value="hybrid">Hybrid</option>
        </select>
        <select v-model="statusFilter" @change="fetchEvents" class="form-input">
          <option value="">All Statuses</option>
          <option value="upcoming">Upcoming</option>
          <option value="ongoing">Ongoing</option>
          <option value="completed">Completed</option>
          <option value="cancelled">Cancelled</option>
        </select>
      </div>

      <!-- Events Table -->
      <div v-if="loading" class="loading">Loading events...</div>

      <div v-else-if="error" class="error-message">{{ error }}</div>

      <div v-else class="events-table-container">
        <table class="events-table">
          <thead>
            <tr>
              <th>Thumbnail</th>
              <th>Title</th>
              <th>Type/Format</th>
              <th>Instructor</th>
              <th>Date & Time</th>
              <th>Duration</th>
              <th>Price</th>
              <th>Attendees</th>
              <th>Status</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="event in events" :key="event.id">
              <td>
                <img
                  v-if="event.thumbnail"
                  :src="`http://localhost:8000/uploads/${event.thumbnail}`"
                  :alt="event.title"
                  class="event-thumbnail"
                />
                <div v-else class="no-thumbnail">📅</div>
              </td>
              <td class="event-title">{{ event.title }}</td>
              <td>
                <span class="type-badge" :class="getTypeBadgeClass(event.event_type)">
                  {{ event.event_type }}
                </span>
                <span class="format-badge" :class="getFormatBadgeClass(event.event_format)">
                  {{ event.event_format }}
                </span>
              </td>
              <td>{{ event.instructor }}</td>
              <td class="date-time">
                <div>{{ formatDate(event.start_datetime) }}</div>
                <div class="time">{{ formatTime(event.start_datetime) }}</div>
              </td>
              <td>{{ event.duration_minutes }}min</td>
              <td class="price">€{{ event.price.toFixed(2) }}</td>
              <td>
                <span class="attendees-count" :class="getCapacityClass(event)">
                  {{ event.current_attendees }}{{ event.max_attendees ? ` / ${event.max_attendees}` : '' }}
                </span>
              </td>
              <td>
                <span class="status-badge" :class="getStatusClass(event.status)">
                  {{ event.status }}
                </span>
              </td>
              <td class="actions">
                <button
                  class="btn-icon"
                  @click="viewEvent(event)"
                  title="View Attendees"
                >
                  👁️
                </button>
                <button
                  class="btn-icon"
                  @click="editEvent(event)"
                  title="Edit"
                >
                  ✏️
                </button>
                <button
                  class="btn-icon danger"
                  @click="confirmDelete(event)"
                  title="Delete"
                >
                  🗑️
                </button>
              </td>
            </tr>
          </tbody>
        </table>

        <div v-if="events.length === 0" class="no-events">
          No events found. Add your first event!
        </div>
      </div>

      <!-- Pagination -->
      <div class="pagination" v-if="events.length > 0">
        <button
          class="btn btn-outline btn-small"
          @click="prevPage"
          :disabled="currentPage === 1"
        >
          Previous
        </button>
        <span class="page-info">Page {{ currentPage }}</span>
        <button
          class="btn btn-outline btn-small"
          @click="nextPage"
          :disabled="events.length < pageSize"
        >
          Next
        </button>
      </div>
    </div>

    <!-- Add/Edit Modal -->
    <div v-if="showAddModal || showEditModal" class="modal-overlay" @click="closeModal">
      <div class="modal modal-xlarge" @click.stop>
        <div class="modal-header">
          <h2>{{ showEditModal ? 'Edit Event' : 'Add New Event' }}</h2>
          <button class="close-btn" @click="closeModal">✕</button>
        </div>

        <form @submit.prevent="saveEvent" class="event-form">
          <div class="form-group">
            <label class="form-label">Title *</label>
            <input
              type="text"
              v-model="eventForm.title"
              class="form-input"
              required
            />
          </div>

          <div class="form-group">
            <label class="form-label">Description *</label>
            <textarea
              v-model="eventForm.description"
              class="form-input"
              rows="3"
              required
            ></textarea>
          </div>

          <!-- Thumbnail Upload -->
          <div class="form-group">
            <label class="form-label">Thumbnail Image</label>
            
            <div v-if="eventForm.thumbnail && !imagePreview" class="image-preview-container">
              <img
                :src="`http://localhost:8000/uploads/${eventForm.thumbnail}`"
                alt="Current thumbnail"
                class="image-preview"
              />
              <p class="current-image-label">Current Thumbnail</p>
            </div>

            <div v-if="imagePreview" class="image-preview-container">
              <img :src="imagePreview" alt="New thumbnail preview" class="image-preview" />
              <p class="current-image-label">New Thumbnail (Preview)</p>
            </div>

            <div class="file-input-wrapper">
              <input
                type="file"
                ref="fileInput"
                @change="handleFileSelect"
                accept="image/*"
                class="file-input"
                id="thumbnailInput"
              />
              <label for="thumbnailInput" class="file-input-label">
                📁 Choose Image
              </label>
              <span v-if="selectedFile" class="file-name">{{ selectedFile.name }}</span>
              <button
                v-if="selectedFile || eventForm.thumbnail"
                type="button"
                class="btn-clear-image"
                @click="clearImage"
              >
                ✕
              </button>
            </div>
            <p class="form-hint">Recommended: 800x450px, PNG or JPG, max 5MB</p>
          </div>

          <div class="form-row">
            <div class="form-group">
              <label class="form-label">Event Type *</label>
              <select v-model="eventForm.event_type" class="form-input" required>
                <option value="workshop">Workshop</option>
                <option value="webinar">Webinar</option>
                <option value="masterclass">Masterclass</option>
                <option value="seminar">Seminar</option>
                <option value="conference">Conference</option>
              </select>
            </div>

            <div class="form-group">
              <label class="form-label">Format *</label>
              <select v-model="eventForm.event_format" class="form-input" required>
                <option value="online">Online</option>
                <option value="live">Live</option>
                <option value="hybrid">Hybrid</option>
              </select>
            </div>
          </div>

          <div class="form-row">
            <div class="form-group">
              <label class="form-label">Instructor *</label>
              <input
                type="text"
                v-model="eventForm.instructor"
                class="form-input"
                required
              />
            </div>

            <div class="form-group">
              <label class="form-label">Category *</label>
              <input
                type="text"
                v-model="eventForm.category"
                class="form-input"
                required
              />
            </div>
          </div>

          <div class="form-row">
            <div class="form-group">
              <label class="form-label">Start Date & Time *</label>
              <input
                type="datetime-local"
                v-model="eventForm.start_datetime"
                class="form-input"
                required
              />
            </div>

            <div class="form-group">
              <label class="form-label">End Date & Time *</label>
              <input
                type="datetime-local"
                v-model="eventForm.end_datetime"
                class="form-input"
                required
              />
            </div>
          </div>

          <div class="form-row">
            <div class="form-group">
              <label class="form-label">Duration (minutes) *</label>
              <input
                type="number"
                v-model="eventForm.duration_minutes"
                class="form-input"
                required
              />
            </div>

            <div class="form-group">
              <label class="form-label">Price (€) *</label>
              <input
                type="number"
                step="0.01"
                v-model="eventForm.price"
                class="form-input"
                required
              />
            </div>
          </div>

          <div class="form-row">
            <div class="form-group">
              <label class="form-label">Max Attendees</label>
              <input
                type="number"
                v-model="eventForm.max_attendees"
                class="form-input"
                placeholder="Leave empty for unlimited"
              />
            </div>

            <div class="form-group">
              <label class="form-label">Language</label>
              <input
                type="text"
                v-model="eventForm.language"
                class="form-input"
              />
            </div>
          </div>

          <div class="form-group" v-if="eventForm.event_format !== 'online'">
            <label class="form-label">Location</label>
            <input
              type="text"
              v-model="eventForm.location"
              class="form-input"
              placeholder="Venue address"
            />
          </div>

          <div class="form-group" v-if="eventForm.event_format !== 'live'">
            <label class="form-label">Meeting Link</label>
            <input
              type="url"
              v-model="eventForm.meeting_link"
              class="form-input"
              placeholder="https://meet.example.com/..."
            />
          </div>

          <div class="form-group" v-if="showEditModal">
            <label class="form-label">Status</label>
            <select v-model="eventForm.status" class="form-input">
              <option value="upcoming">Upcoming</option>
              <option value="ongoing">Ongoing</option>
              <option value="completed">Completed</option>
              <option value="cancelled">Cancelled</option>
            </select>
          </div>

          <div class="form-group">
            <label class="form-label">
              <input type="checkbox" v-model="eventForm.is_published" />
              Published (visible to users)
            </label>
          </div>

          <div class="form-actions">
            <button type="button" class="btn btn-outline" @click="closeModal">
              Cancel
            </button>
            <button type="submit" class="btn btn-primary" :disabled="saving || uploadingImage">
              {{ uploadingImage ? 'Uploading...' : saving ? 'Saving...' : 'Save Event' }}
            </button>
          </div>
        </form>
      </div>
    </div>

    <!-- View Attendees Modal -->
    <div v-if="showAttendeesModal" class="modal-overlay" @click="closeAttendeesModal">
      <div class="modal modal-large" @click.stop>
        <div class="modal-header">
          <h2>Event Attendees - {{ selectedEvent?.title }}</h2>
          <button class="close-btn" @click="closeAttendeesModal">✕</button>
        </div>

        <div class="modal-body" v-if="selectedEvent">
          <div class="attendees-info">
            <p><strong>Total Registered:</strong> {{ selectedEvent.current_attendees }}{{ selectedEvent.max_attendees ? ` / ${selectedEvent.max_attendees}` : '' }}</p>
            <p><strong>Start:</strong> {{ formatDateTime(selectedEvent.start_datetime) }}</p>
          </div>

          <div v-if="attendees.length > 0" class="attendees-list">
            <table class="attendees-table">
              <thead>
                <tr>
                  <th>Name</th>
                  <th>Email</th>
                  <th>Registered</th>
                  <th>Attended</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="attendee in attendees" :key="attendee.user_id">
                  <td>{{ attendee.first_name }} {{ attendee.last_name }}</td>
                  <td>{{ attendee.email }}</td>
                  <td>{{ formatDate(attendee.registered_at) }}</td>
                  <td>
                    <input
                      type="checkbox"
                      :checked="attendee.attended"
                      @change="toggleAttendance(attendee)"
                    />
                  </td>
                </tr>
              </tbody>
            </table>
          </div>
          <div v-else class="no-attendees">
            No attendees registered yet.
          </div>
        </div>

        <div class="form-actions">
          <button class="btn btn-outline" @click="closeAttendeesModal">
            Close
          </button>
        </div>
      </div>
    </div>

    <!-- Delete Confirmation Modal -->
    <div v-if="showDeleteModal" class="modal-overlay" @click="showDeleteModal = false">
      <div class="modal modal-small" @click.stop>
        <div class="modal-header">
          <h2>Confirm Delete</h2>
          <button class="close-btn" @click="showDeleteModal = false">✕</button>
        </div>
        <div class="modal-body">
          <p>Are you sure you want to delete "{{ eventToDelete?.title }}"?</p>
          <p class="warning-text">This action cannot be undone. All registrations will be lost.</p>
        </div>
        <div class="form-actions">
          <button class="btn btn-outline" @click="showDeleteModal = false">
            Cancel
          </button>
          <button class="btn btn-primary" style="background-color: #ed3c0d" @click="deleteEvent">
            Delete
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import axios from 'axios'
import AdminNav from '../../components/AdminNav.vue'

const events = ref([])
const attendees = ref([])
const loading = ref(true)
const error = ref(null)
const searchQuery = ref('')
const typeFilter = ref('')
const formatFilter = ref('')
const statusFilter = ref('')
const currentPage = ref(1)
const pageSize = 20

const showAddModal = ref(false)
const showEditModal = ref(false)
const showAttendeesModal = ref(false)
const showDeleteModal = ref(false)
const selectedEvent = ref(null)
const eventToDelete = ref(null)
const saving = ref(false)

// Image upload
const selectedFile = ref(null)
const imagePreview = ref(null)
const fileInput = ref(null)
const uploadingImage = ref(false)

const eventForm = ref({
  title: '',
  description: '',
  event_type: 'workshop',
  event_format: 'online',
  instructor: '',
  start_datetime: '',
  end_datetime: '',
  duration_minutes: 60,
  price: 0,
  max_attendees: null,
  location: '',
  meeting_link: '',
  category: '',
  language: 'English',
  status: 'upcoming',
  is_published: true
})

let searchTimeout = null

const debouncedSearch = () => {
  clearTimeout(searchTimeout)
  searchTimeout = setTimeout(() => {
    fetchEvents()
  }, 500)
}

const fetchEvents = async () => {
  try {
    loading.value = true
    const params = {
      skip: (currentPage.value - 1) * pageSize,
      limit: pageSize
    }
    
    if (searchQuery.value) params.search = searchQuery.value
    if (typeFilter.value) params.event_type = typeFilter.value
    if (formatFilter.value) params.event_format = formatFilter.value
    if (statusFilter.value) params.status = statusFilter.value

    const token = localStorage.getItem('access_token')
    const response = await axios.get('http://localhost:8000/api/events/', {
      params,
      headers: { Authorization: `Bearer ${token}` }
    })
    events.value = response.data
  } catch (err) {
    error.value = 'Failed to load events'
    console.error('Fetch events error:', err)
  } finally {
    loading.value = false
  }
}

const viewEvent = async (event) => {
  try {
    const token = localStorage.getItem('access_token')
    const response = await axios.get(`http://localhost:8000/api/events/${event.id}`, {
      headers: { Authorization: `Bearer ${token}` }
    })
    selectedEvent.value = response.data
    attendees.value = response.data.attendees || []
    showAttendeesModal.value = true
  } catch (err) {
    alert('Failed to load event details')
    console.error('Load event error:', err)
  }
}

const editEvent = (event) => {
  // Convert datetime strings to local datetime-local format
  const start = new Date(event.start_datetime)
  const end = new Date(event.end_datetime)
  
  eventForm.value = {
    ...event,
    start_datetime: formatDateTimeLocal(start),
    end_datetime: formatDateTimeLocal(end)
  }
  selectedFile.value = null
  imagePreview.value = null
  showEditModal.value = true
}

const confirmDelete = (event) => {
  eventToDelete.value = event
  showDeleteModal.value = true
}

const getTypeBadgeClass = (type) => {
  const typeMap = {
    workshop: 'type-workshop',
    webinar: 'type-webinar',
    masterclass: 'type-masterclass',
    seminar: 'type-seminar',
    conference: 'type-conference'
  }
  return typeMap[type] || ''
}

const getFormatBadgeClass = (format) => {
  const formatMap = {
    online: 'format-online',
    live: 'format-live',
    hybrid: 'format-hybrid'
  }
  return formatMap[format] || ''
}

const getStatusClass = (status) => {
  const statusMap = {
    upcoming: 'status-upcoming',
    ongoing: 'status-ongoing',
    completed: 'status-completed',
    cancelled: 'status-cancelled'
  }
  return statusMap[status] || ''
}

const getCapacityClass = (event) => {
  if (!event.max_attendees) return ''
  const ratio = event.current_attendees / event.max_attendees
  if (ratio >= 0.9) return 'capacity-full'
  if (ratio >= 0.7) return 'capacity-high'
  return ''
}

const formatDate = (dateString) => {
  const date = new Date(dateString)
  return date.toLocaleDateString('en-GB', {
    year: 'numeric',
    month: 'short',
    day: 'numeric'
  })
}

const formatTime = (dateString) => {
  const date = new Date(dateString)
  return date.toLocaleTimeString('en-GB', {
    hour: '2-digit',
    minute: '2-digit'
  })
}

const formatDateTime = (dateString) => {
  return `${formatDate(dateString)} ${formatTime(dateString)}`
}

const formatDateTimeLocal = (date) => {
  const year = date.getFullYear()
  const month = String(date.getMonth() + 1).padStart(2, '0')
  const day = String(date.getDate()).padStart(2, '0')
  const hours = String(date.getHours()).padStart(2, '0')
  const minutes = String(date.getMinutes()).padStart(2, '0')
  return `${year}-${month}-${day}T${hours}:${minutes}`
}

const handleFileSelect = (event) => {
  const file = event.target.files[0]
  if (file) {
    if (file.size > 5 * 1024 * 1024) {
      alert('File size must be less than 5MB')
      return
    }
    
    if (!file.type.startsWith('image/')) {
      alert('Please select an image file')
      return
    }
    
    selectedFile.value = file
    
    const reader = new FileReader()
    reader.onload = (e) => {
      imagePreview.value = e.target.result
    }
    reader.readAsDataURL(file)
  }
}

const clearImage = () => {
  selectedFile.value = null
  imagePreview.value = null
  if (fileInput.value) {
    fileInput.value.value = ''
  }
  if (showEditModal.value) {
    eventForm.value.thumbnail = null
  }
}

const uploadThumbnail = async (eventId) => {
  if (!selectedFile.value) return true
  
  try {
    uploadingImage.value = true
    const formData = new FormData()
    formData.append('file', selectedFile.value)
    
    const token = localStorage.getItem('access_token')
    await axios.post(
      `http://localhost:8000/api/events/${eventId}/thumbnail`,
      formData,
      {
        headers: {
          Authorization: `Bearer ${token}`,
          'Content-Type': 'multipart/form-data'
        }
      }
    )
    return true
  } catch (err) {
    console.error('Upload thumbnail error:', err)
    alert('Failed to upload thumbnail image')
    return false
  } finally {
    uploadingImage.value = false
  }
}

const toggleAttendance = async (attendee) => {
  try {
    const token = localStorage.getItem('access_token')
    await axios.patch(
      `http://localhost:8000/api/events/${selectedEvent.value.id}/attendees/${attendee.user_id}/attendance`,
      null,
      {
        params: { attended: !attendee.attended },
        headers: { Authorization: `Bearer ${token}` }
      }
    )
    attendee.attended = !attendee.attended
  } catch (err) {
    alert('Failed to update attendance')
    console.error('Update attendance error:', err)
  }
}

const deleteEvent = async () => {
  try {
    const token = localStorage.getItem('access_token')
    await axios.delete(`http://localhost:8000/api/events/${eventToDelete.value.id}`, {
      headers: { Authorization: `Bearer ${token}` }
    })
    showDeleteModal.value = false
    eventToDelete.value = null
    await fetchEvents()
  } catch (err) {
    alert('Failed to delete event')
    console.error('Delete error:', err)
  }
}

const saveEvent = async () => {
  try {
    saving.value = true
    const token = localStorage.getItem('access_token')
    
    // Convert datetime-local to ISO format
    const formData = {
      ...eventForm.value,
      start_datetime: new Date(eventForm.value.start_datetime).toISOString(),
      end_datetime: new Date(eventForm.value.end_datetime).toISOString()
    }
    
    let eventId
    
    if (showEditModal.value) {
      await axios.put(
        `http://localhost:8000/api/events/${eventForm.value.id}`,
        formData,
        { headers: { Authorization: `Bearer ${token}` } }
      )
      eventId = eventForm.value.id
    } else {
      const response = await axios.post(
        'http://localhost:8000/api/events/',
        formData,
        { headers: { Authorization: `Bearer ${token}` } }
      )
      eventId = response.data.id
    }
    
    if (selectedFile.value) {
      const uploadSuccess = await uploadThumbnail(eventId)
      if (!uploadSuccess) {
        alert('Event saved but image upload failed. You can try uploading the image again by editing the event.')
      }
    }
    
    closeModal()
    await fetchEvents()
  } catch (err) {
    alert('Failed to save event')
    console.error('Save error:', err)
  } finally {
    saving.value = false
  }
}

const closeModal = () => {
  showAddModal.value = false
  showEditModal.value = false
  selectedFile.value = null
  imagePreview.value = null
  if (fileInput.value) {
    fileInput.value.value = ''
  }
  eventForm.value = {
    title: '',
    description: '',
    event_type: 'workshop',
    event_format: 'online',
    instructor: '',
    start_datetime: '',
    end_datetime: '',
    duration_minutes: 60,
    price: 0,
    max_attendees: null,
    location: '',
    meeting_link: '',
    category: '',
    language: 'English',
    status: 'upcoming',
    is_published: true
  }
}

const closeAttendeesModal = () => {
  showAttendeesModal.value = false
  selectedEvent.value = null
  attendees.value = []
}

const nextPage = () => {
  currentPage.value++
  fetchEvents()
}

const prevPage = () => {
  if (currentPage.value > 1) {
    currentPage.value--
    fetchEvents()
  }
}

onMounted(() => {
  fetchEvents()
})
</script>

<style lang="scss" scoped>
@import '../../assets/styles/variables.scss';

.event-management {
  min-height: calc(100vh - 200px);
  background-color: $bg-light;
}

.header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: $spacing-lg;

  h1 {
    font-size: 2rem;
    color: $text-color;
  }
}

.filters {
  display: grid;
  grid-template-columns: 2fr 1fr 1fr 1fr;
  gap: $spacing-md;
  margin-bottom: $spacing-lg;

  @media (max-width: $breakpoint-mobile) {
    grid-template-columns: 1fr;
  }
}

.events-table-container {
  background: white;
  border-radius: $border-radius-lg;
  box-shadow: $shadow-sm;
  overflow-x: auto;
}

.events-table {
  width: 100%;
  border-collapse: collapse;

  thead {
    background: $bg-light;
    
    th {
      padding: $spacing-md;
      text-align: left;
      font-weight: 700;
      color: $text-color;
      font-size: $font-size-small;
      text-transform: uppercase;
      letter-spacing: 1px;
      border-bottom: 2px solid $border-color;
      white-space: nowrap;
    }
  }

  tbody {
    tr {
      border-bottom: 1px solid $border-color;
      transition: background 0.2s ease;

      &:hover {
        background: $bg-light;
      }
    }

    td {
      padding: $spacing-md;
      color: $text-color;
      font-size: $font-size-base;
    }
  }
}

.event-thumbnail {
  width: 80px;
  height: 45px;
  object-fit: cover;
  border-radius: $border-radius;
}

.no-thumbnail {
  width: 80px;
  height: 45px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: $bg-gray;
  border-radius: $border-radius;
  font-size: 1.5rem;
}

.event-title {
  font-weight: 600;
  color: $text-color;
}

.type-badge, .format-badge {
  display: inline-block;
  padding: 2px 8px;
  border-radius: $border-radius;
  font-size: $font-size-small;
  font-weight: 600;
  text-transform: capitalize;
  margin-right: $spacing-xs;
  margin-bottom: 2px;
}

.type-workshop { background: rgba(113, 197, 93, 0.1); color: $primary-color; }
.type-webinar { background: rgba(66, 153, 225, 0.1); color: #4299e1; }
.type-masterclass { background: rgba(237, 137, 54, 0.1); color: $warning-color; }
.type-seminar { background: rgba(128, 90, 213, 0.1); color: #805ad5; }
.type-conference { background: rgba(237, 60, 13, 0.1); color: $error-color; }

.format-online { background: rgba(66, 153, 225, 0.1); color: #4299e1; }
.format-live { background: rgba(237, 60, 13, 0.1); color: $error-color; }
.format-hybrid { background: rgba(237, 137, 54, 0.1); color: $warning-color; }

.date-time {
  font-size: $font-size-small;
  
  .time {
    color: $text-light;
    margin-top: 2px;
  }
}

.price {
  font-weight: 700;
  color: $primary-color;
}

.attendees-count {
  font-size: $font-size-small;
  font-weight: 600;
  
  &.capacity-high {
    color: $warning-color;
  }
  
  &.capacity-full {
    color: $error-color;
  }
}

.status-badge {
  display: inline-block;
  padding: 4px 12px;
  border-radius: $border-radius-round;
  font-size: $font-size-small;
  font-weight: 600;
  text-transform: capitalize;

  &.status-upcoming {
    background: rgba(66, 153, 225, 0.1);
    color: #4299e1;
  }

  &.status-ongoing {
    background: rgba(113, 197, 93, 0.1);
    color: $primary-color;
  }

  &.status-completed {
    background: rgba(156, 163, 175, 0.1);
    color: #6b7280;
  }

  &.status-cancelled {
    background: rgba(237, 60, 13, 0.1);
    color: $error-color;
  }
}

.actions {
  display: flex;
  gap: $spacing-xs;
}

.btn-icon {
  background: none;
  border: none;
  padding: 8px;
  cursor: pointer;
  font-size: 1.2rem;
  border-radius: $border-radius;
  transition: background 0.2s ease;

  &:hover {
    background: $bg-light;
  }

  &.danger:hover {
    background: rgba(237, 60, 13, 0.1);
  }
}

.pagination {
  display: flex;
  justify-content: center;
  align-items: center;
  gap: $spacing-md;
  margin-top: $spacing-lg;

  .page-info {
    color: $text-light;
    font-weight: 600;
  }
}

.no-events {
  text-align: center;
  padding: $spacing-xl;
  color: $text-light;
}

// Modal Styles
.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
  padding: $spacing-md;
  overflow-y: auto;
}

.modal {
  background: white;
  border-radius: $border-radius-lg;
  box-shadow: $shadow-lg;
  width: 100%;
  max-width: 600px;
  max-height: 90vh;
  overflow-y: auto;

  &.modal-small {
    max-width: 400px;
  }

  &.modal-large {
    max-width: 800px;
  }

  &.modal-xlarge {
    max-width: 900px;
  }
}

.modal-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: $spacing-lg;
  border-bottom: 1px solid $border-color;

  h2 {
    font-size: 1.5rem;
    color: $text-color;
    margin: 0;
  }
}

.close-btn {
  background: none;
  border: none;
  font-size: 1.5rem;
  cursor: pointer;
  color: $text-light;
  padding: 0;
  width: 32px;
  height: 32px;
  border-radius: $border-radius;
  transition: all 0.2s ease;

  &:hover {
    background: $bg-light;
    color: $text-color;
  }
}

.modal-body {
  padding: $spacing-lg;

  .warning-text {
    color: $error-color;
    font-weight: 600;
    margin-top: $spacing-sm;
  }
}

.event-form {
  padding: $spacing-lg;
}

.form-row {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: $spacing-md;

  @media (max-width: $breakpoint-mobile) {
    grid-template-columns: 1fr;
  }
}

.form-actions {
  display: flex;
  justify-content: flex-end;
  gap: $spacing-sm;
  margin-top: $spacing-lg;
  padding-top: $spacing-lg;
  border-top: 1px solid $border-color;
}

.loading, .error-message {
  text-align: center;
  padding: $spacing-xl;
  font-size: $font-size-large;
}

.error-message {
  color: $error-color;
}

// Image Upload Styles
.image-preview-container {
  margin-bottom: $spacing-md;
  text-align: center;
}

.image-preview {
  max-width: 300px;
  max-height: 200px;
  object-fit: contain;
  border-radius: $border-radius;
  box-shadow: $shadow-sm;
  border: 2px solid $border-color;
}

.current-image-label {
  margin-top: $spacing-xs;
  font-size: $font-size-small;
  color: $text-light;
  font-weight: 600;
}

.file-input-wrapper {
  display: flex;
  align-items: center;
  gap: $spacing-sm;
  flex-wrap: wrap;
}

.file-input {
  display: none;
}

.file-input-label {
  display: inline-block;
  padding: 10px 20px;
  background: $bg-light;
  color: $text-color;
  border: 2px solid $border-color;
  border-radius: $border-radius;
  cursor: pointer;
  font-weight: 600;
  font-size: $font-size-base;
  transition: all 0.2s ease;

  &:hover {
    background: $primary-color;
    color: white;
    border-color: $primary-color;
  }
}

.file-name {
  font-size: $font-size-small;
  color: $text-light;
  max-width: 200px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.btn-clear-image {
  background: $error-color;
  color: white;
  border: none;
  border-radius: 50%;
  width: 28px;
  height: 28px;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  font-size: 1rem;
  font-weight: bold;
  transition: all 0.2s ease;

  &:hover {
    background: darken($error-color, 10%);
    transform: scale(1.1);
  }
}

.form-hint {
  margin-top: $spacing-xs;
  font-size: $font-size-small;
  color: $text-light;
  font-style: italic;
}

// Attendees
.attendees-info {
  background: $bg-light;
  padding: $spacing-md;
  border-radius: $border-radius;
  margin-bottom: $spacing-md;
  
  p {
    margin: $spacing-xs 0;
  }
}

.attendees-list {
  max-height: 400px;
  overflow-y: auto;
}

.attendees-table {
  width: 100%;
  border-collapse: collapse;

  thead {
    background: $bg-light;
    position: sticky;
    top: 0;
    
    th {
      padding: $spacing-sm;
      text-align: left;
      font-size: $font-size-small;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.5px;
    }
  }

  tbody {
    td {
      padding: $spacing-sm;
      border-bottom: 1px solid $border-color;
    }
  }
}

.no-attendees {
  text-align: center;
  padding: $spacing-xl;
  color: $text-light;
}
</style>
