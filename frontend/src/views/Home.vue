<template>
  <div class="home">
    <section class="hero">
      <div class="container">
        <h1>Welcome to SCIOM Learning Center</h1>
        <p class="hero-subtitle">Discover a world of knowledge and imagination</p>
        <router-link to="/books" class="btn btn-primary btn-large">Browse Books</router-link>
      </div>
    </section>

    <section class="featured-books py-4">
      <div class="container">
        <div class="section-header">
          <h2>Featured Books</h2>
          <router-link to="/books" class="view-all-link">View All Books →</router-link>
        </div>
        
        <div v-if="booksLoading" class="text-center">
          <p>Loading books...</p>
        </div>

        <div v-else-if="booksError" class="text-center">
          <p class="text-muted">{{ booksError }}</p>
        </div>

        <div v-else class="grid grid-4">
          <BookCard 
            v-for="book in featuredBooks" 
            :key="book.id" 
            :book="book" 
          />
        </div>
      </div>
    </section>

    <section class="upcoming-events py-4 bg-white">
      <div class="container">
        <h2 class="text-center mb-3">Upcoming Events</h2>
        
        <div v-if="eventsLoading" class="text-center">
          <p>Loading events...</p>
        </div>

        <div v-else-if="eventsError" class="text-center">
          <p class="text-muted">{{ eventsError }}</p>
        </div>

        <div v-else-if="upcomingEvents.length === 0" class="text-center">
          <p class="text-muted">No upcoming events at the moment. Check back soon!</p>
        </div>

        <div v-else class="grid grid-3">
          <EventCard 
            v-for="event in upcomingEvents" 
            :key="event.id" 
            :event="event" 
          />
        </div>
      </div>
    </section>

    <section class="about py-4">
      <div class="container">
        <div class="about-content">
          <div class="about-text">
            <h2>About SCIOM Learning Center</h2>
            <p>
              At SCIOM Learning Center, we empower growth through knowledge. Whether you're exploring 
              our curated collection of books, enrolling in specialized courses, or joining live events, 
              we provide the resources you need to expand your horizons.
            </p>
            <p>
              Powered by the same innovation and research-driven approach that defines SCIOM, we bring 
              you a comprehensive learning experience.
            </p>
            <router-link to="/books" class="btn btn-outline">Explore Our Collection</router-link>
          </div>
        </div>
      </div>
    </section>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import axios from 'axios'
import { useBooksStore } from '../stores/books'
import BookCard from '../components/BookCard.vue'
import EventCard from '../components/EventCard.vue'

const booksStore = useBooksStore()

// Books state
const featuredBooks = ref([])
const booksLoading = ref(true)
const booksError = ref(null)

// Events state
const upcomingEvents = ref([])
const eventsLoading = ref(true)
const eventsError = ref(null)

// Fetch featured books
const fetchFeaturedBooks = async () => {
  try {
    const books = await booksStore.fetchBooks({ limit: 8, sort_by: 'rating_avg', sort_order: 'desc' })
    featuredBooks.value = books
  } catch (err) {
    booksError.value = 'Failed to load featured books'
  } finally {
    booksLoading.value = false
  }
}

// Fetch upcoming events
const fetchUpcomingEvents = async () => {
  try {
    const response = await axios.get('http://localhost:8000/api/events/', {
      params: {
        status: 'upcoming',
        limit: 6,
        sort_by: 'start_datetime',
        sort_order: 'asc'
      }
    })
    upcomingEvents.value = response.data.events || []
  } catch (err) {
    eventsError.value = 'Failed to load upcoming events'
    console.error('Error fetching events:', err)
  } finally {
    eventsLoading.value = false
  }
}

onMounted(() => {
  fetchFeaturedBooks()
  fetchUpcomingEvents()
})
</script>

<style lang="scss" scoped>
@import '../assets/styles/variables.scss';

.hero {
  background: linear-gradient(135deg, $primary-color 0%, $primary-dark 100%);
  color: white;
  padding: $spacing-xl * 2 0;
  text-align: center;

  h1 {
    color: white;
    font-size: 3rem;
    margin-bottom: $spacing-md;
  }

  .hero-subtitle {
    font-size: 1.5rem;
    margin-bottom: $spacing-lg;
    opacity: 0.9;
  }

  @media (max-width: $breakpoint-mobile) {
    padding: $spacing-xl 0;

    h1 {
      font-size: 2rem;
    }

    .hero-subtitle {
      font-size: 1.2rem;
    }
  }
}

.featured-books {
  background-color: $bg-light;
}

.upcoming-events {
  background-color: white;
}

.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: $spacing-lg;

  h2 {
    margin: 0;
  }

  .view-all-link {
    color: $primary-color;
    font-size: 1rem;
    font-weight: 500;
    transition: color 0.3s;

    &:hover {
      color: $primary-dark;
    }
  }

  @media (max-width: $breakpoint-mobile) {
    flex-direction: column;
    gap: $spacing-sm;
    align-items: flex-start;
  }
}

.about {
  background-color: $bg-light;

  .about-content {
    max-width: 800px;
    margin: 0 auto;
  }

  .about-text {
    h2 {
      margin-bottom: $spacing-md;
      color: $primary-color;
    }

    p {
      font-size: 1.1rem;
      line-height: 1.8;
      margin-bottom: $spacing-md;
      color: $text-light;
    }
  }
}

.bg-white {
  background-color: white;
}
</style>
