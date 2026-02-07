<template>
  <div class="home">
    <section class="hero">
      <div class="container">
        <h1>Welcome to SCIOM Bookstore</h1>
        <p class="hero-subtitle">Discover a world of knowledge and imagination</p>
        <router-link to="/books" class="btn btn-primary btn-large">Browse Books</router-link>
      </div>
    </section>

    <section class="featured-books py-4">
      <div class="container">
        <h2 class="text-center mb-3">Featured Books</h2>
        
        <div v-if="loading" class="text-center">
          <p>Loading books...</p>
        </div>

        <div v-else-if="error" class="text-center">
          <p class="text-muted">{{ error }}</p>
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

    <section class="about py-4 bg-white">
      <div class="container">
        <div class="about-content">
          <div class="about-text">
            <h2>About SCIOM Bookstore</h2>
            <p>
              At SCIOM Bookstore, we believe in the power of books to transform lives and expand horizons. 
              Our carefully curated collection spans across genres, from scientific literature to fiction, 
              ensuring there's something for every reader.
            </p>
            <p>
              Powered by the same innovation and research-driven approach that defines SCIOM, we bring 
              you a modern, seamless bookstore experience.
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
import { useBooksStore } from '../stores/books'
import BookCard from '../components/BookCard.vue'

const booksStore = useBooksStore()
const featuredBooks = ref([])
const loading = ref(true)
const error = ref(null)

onMounted(async () => {
  try {
    const books = await booksStore.fetchBooks({ limit: 8, sort_by: 'rating_avg', sort_order: 'desc' })
    featuredBooks.value = books
  } catch (err) {
    error.value = 'Failed to load featured books'
  } finally {
    loading.value = false
  }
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

.about {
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
