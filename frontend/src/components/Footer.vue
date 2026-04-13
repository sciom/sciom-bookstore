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
            <li><router-link to="/shipping">Shipping Info</router-link></li>
            <li><router-link to="/returns">Returns</router-link></li>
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
  background-color: #2a2c30;
  color: white;
  padding: 50px 0 0;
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
  h4 {
    color: white;
    margin-bottom: 20px;
    font-size: 13px;
    font-weight: 700;
    letter-spacing: $letter-spacing-wide;
    text-transform: uppercase;
  }
  
  h5 {
    color: white;
    margin-bottom: 20px;
    font-size: 14px;
    font-weight: 500;
  }

  p {
    color: rgba(255, 255, 255, 0.8);
    font-size: 12px;
    font-weight: 300;
    letter-spacing: 1px;
    line-height: 1.6;
  }

  ul {
    list-style: none;
    padding: 0;

    li {
      margin-bottom: $spacing-xs;
      line-height: 30px;

      a {
        color: rgba(255, 255, 255, 0.8);
        text-decoration: none;
        font-size: 12px;
        font-weight: 400;
        letter-spacing: $letter-spacing-wide;
        transition: color $transition-fast;

        &:hover {
          color: white;
        }
      }
    }
  }

  a {
    color: rgba(255, 255, 255, 0.8);
    letter-spacing: 0;
    
    &:hover {
      color: white;
    }
  }
}

.footer-bottom {
  background: #fff;
  text-align: center;
  padding: 25px;
  margin: 0;

  p {
    color: $text-color;
    font-size: 14px;
    font-weight: normal;
    letter-spacing: 0;
    margin: 0;
    font-family: $font-family;
  }
  
  a {
    color: $primary-color;
    letter-spacing: 0;
  }
}
</style>
