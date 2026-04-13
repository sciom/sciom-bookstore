<template>
  <div class="book-card" @click="goToBook">
    <div class="book-cover">
      <img 
        v-if="book.cover_image" 
        :src="`/uploads/${book.cover_image}`" 
        :alt="book.title"
      />
      <div v-else class="book-cover-placeholder">
        <span>No Image</span>
      </div>
    </div>

    <div class="book-info">
      <h3 class="book-title">{{ book.title }}</h3>
      <p class="book-author">{{ book.author }}</p>
      
      <div class="book-rating" v-if="book.rating_count > 0">
        <span class="stars">{{ '★'.repeat(Math.round(book.rating_avg)) }}{{ '☆'.repeat(5 - Math.round(book.rating_avg)) }}</span>
        <span class="rating-text">({{ book.rating_count }})</span>
      </div>

      <div class="book-footer">
        <span class="book-price">€{{ book.price.toFixed(2) }}</span>
        <button 
          class="btn btn-primary btn-small"
          @click.stop="addToCart"
          :disabled="book.stock === 0"
        >
          {{ book.stock === 0 ? 'Out of Stock' : 'Add to Cart' }}
        </button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { useRouter } from 'vue-router'
import { useCartStore } from '../stores/cart'

const props = defineProps({
  book: {
    type: Object,
    required: true
  }
})

const router = useRouter()
const cartStore = useCartStore()

const goToBook = () => {
  router.push(`/books/${props.book.id}`)
}

const addToCart = () => {
  cartStore.addItem(props.book)
}
</script>

<style lang="scss" scoped>
@import '../assets/styles/variables.scss';

.book-card {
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

.book-cover {
  width: 100%;
  height: 300px;
  overflow: hidden;
  background-color: $bg-gray;

  img {
    width: 100%;
    height: 100%;
    object-fit: cover;
  }
}

.book-cover-placeholder {
  width: 100%;
  height: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, $bg-gray 0%, $border-color 100%);
  color: $text-muted;
  font-weight: 500;
}

.book-info {
  padding: $spacing-md;
  display: flex;
  flex-direction: column;
  flex: 1;
}

.book-title {
  font-size: 16px;
  font-weight: 400;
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

.book-author {
  color: $text-light;
  font-size: $font-size-small;
  margin-bottom: $spacing-sm;
}

.book-rating {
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

.book-footer {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-top: auto;
  padding-top: $spacing-sm;
}

.book-price {
  font-size: 1.25rem;
  font-weight: 600;
  color: $primary-color;
}
</style>
