<template>
  <div class="admin-nav">
    <div class="container">
      <nav class="nav-links">
        <router-link to="/admin" class="nav-item">
          <span class="icon">📊</span>
          Dashboard
        </router-link>
        <router-link to="/admin/books" class="nav-item">
          <span class="icon">📚</span>
          Books
        </router-link>
        <router-link to="/admin/orders" class="nav-item">
          <span class="icon">📦</span>
          Orders
        </router-link>
        <router-link to="/admin/users" class="nav-item">
          <span class="icon">👥</span>
          Users
        </router-link>
        <router-link to="/admin/courses" class="nav-item">
          <span class="icon">🎓</span>
          Courses
        </router-link>
        <router-link to="/admin/events" class="nav-item">
          <span class="icon">📅</span>
          Events
        </router-link>
      </nav>
    </div>
  </div>
</template>

<script setup>
</script>

<style lang="scss" scoped>
@import '../assets/styles/variables.scss';

.admin-nav {
  background: white;
  border-bottom: 2px solid $border-color;
  padding: $spacing-sm 0;
  margin-bottom: $spacing-lg;
  box-shadow: $shadow-sm;
}

.nav-links {
  display: flex;
  gap: $spacing-xs;
  overflow-x: auto;

  @media (max-width: $breakpoint-mobile) {
    gap: 0;
  }
}

.nav-item {
  display: flex;
  align-items: center;
  gap: $spacing-xs;
  padding: $spacing-sm $spacing-md;
  color: $text-light;
  text-decoration: none;
  border-radius: $border-radius;
  font-weight: 500;
  font-size: $font-size-base;
  letter-spacing: 0;
  transition: all 0.2s ease;
  white-space: nowrap;

  .icon {
    font-size: 1.2rem;
  }

  &:hover {
    background: $bg-light;
    color: $text-color;
  }

  &.router-link-active {
    background: rgba(113, 197, 93, 0.1);
    color: $primary-color;
    font-weight: 600;
  }

  @media (max-width: $breakpoint-mobile) {
    padding: $spacing-sm;
    font-size: $font-size-small;
  }
}
</style>
