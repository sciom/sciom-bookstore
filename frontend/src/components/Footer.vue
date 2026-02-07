<template>
  <footer class="footer">
    <div class="container">
      <div class="footer-content">
        <div class="footer-section">
          <h4>SCIOM Bookstore</h4>
          <p>Your trusted source for quality books powered by science and innovation.</p>
        </div>

        <div class="footer-section">
          <h5>Quick Links</h5>
          <ul>
            <li><router-link to="/books">Browse Books</router-link></li>
            <li><router-link to="/blog">Blog</router-link></li>
            <li><a href="#about">About Us</a></li>
            <li><a href="#contact">Contact</a></li>
          </ul>
        </div>

        <div class="footer-section">
          <h5>Customer Service</h5>
          <ul>
            <li><a href="#shipping">Shipping Info</a></li>
            <li><a href="#returns">Returns</a></li>
            <li><a href="#faq">FAQ</a></li>
            <li><a href="#privacy">Privacy Policy</a></li>
          </ul>
        </div>

        <div class="footer-section">
          <h5>Contact</h5>
          <p>SCIOM d.o.o.<br>
          Fruškogorska 5<br>
          HR-31000 Osijek, Croatia</p>
          <p><a href="mailto:info@sciombooks.ai">info@sciombooks.ai</a></p>
        </div>
      </div>

      <div class="footer-bottom">
        <p>&copy; {{ currentYear }} SCIOM Bookstore. All rights reserved.</p>
      </div>
    </div>
  </footer>
</template>

<script setup>
import { computed } from 'vue'

const currentYear = computed(() => new Date().getFullYear())
</script>

<style lang="scss" scoped>
@import '../assets/styles/variables.scss';

.footer {
  background-color: $primary-dark;
  color: white;
  padding: $spacing-xl 0 $spacing-md;
  margin-top: $spacing-xl;
}

.footer-content {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: $spacing-lg;
  margin-bottom: $spacing-lg;

  @media (max-width: $breakpoint-tablet) {
    grid-template-columns: repeat(2, 1fr);
  }

  @media (max-width: $breakpoint-mobile) {
    grid-template-columns: 1fr;
  }
}

.footer-section {
  h4, h5 {
    color: white;
    margin-bottom: $spacing-sm;
  }

  p {
    color: rgba(255, 255, 255, 0.8);
    font-size: $font-size-small;
    line-height: 1.6;
  }

  ul {
    list-style: none;
    padding: 0;

    li {
      margin-bottom: $spacing-xs;

      a {
        color: rgba(255, 255, 255, 0.8);
        text-decoration: none;
        font-size: $font-size-small;
        transition: color $transition-fast;

        &:hover {
          color: white;
        }
      }
    }
  }

  a {
    color: rgba(255, 255, 255, 0.8);
    
    &:hover {
      color: white;
    }
  }
}

.footer-bottom {
  border-top: 1px solid rgba(255, 255, 255, 0.2);
  padding-top: $spacing-md;
  text-align: center;

  p {
    color: rgba(255, 255, 255, 0.6);
    font-size: $font-size-small;
    margin: 0;
  }
}
</style>
