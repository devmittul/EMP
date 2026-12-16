<template>
  <nav class="it-legacy-sidebar" aria-label="Admin navigation">
    <router-link
      v-for="item in adminItems"
      :key="item.to"
      :to="item.to"
      class="it-legacy-sidebar__link"
    >
      {{ item.label }}
    </router-link>
  </nav>
</template>

<script setup>
import { ROLE_NAVIGATION } from '@/config/navigation'

const adminItems = ROLE_NAVIGATION.admin.items
</script>

<style scoped>
.it-legacy-sidebar {
  background-color: var(--it-primary);
  border-radius: var(--it-radius);
  padding: var(--it-space-1);
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.it-legacy-sidebar__link {
  padding: var(--it-space-1) var(--it-space-2);
  border-radius: var(--it-radius);
  color: var(--it-text-on-teal-muted);
  font-size: var(--it-font-size-body);
  font-weight: 500;
}

.it-legacy-sidebar__link.router-link-active {
  background-color: var(--it-primary-hover);
  color: var(--it-text-on-teal);
  border-left: 3px solid var(--it-accent);
}
</style>
