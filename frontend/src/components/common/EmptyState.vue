<template>
  <div class="it-empty">
    <p class="it-empty__title">{{ title }}</p>
    <p v-if="description" class="it-empty__desc">{{ description }}</p>
  </div>
</template>

<script setup>
defineProps({
  title: {
    type: String,
    required: true
  },
  description: {
    type: String,
    default: ''
  }
})
</script>

<style scoped>
.it-empty {
  padding: var(--it-space-6) var(--it-space-3);
  text-align: center;
}

.it-empty__title {
  margin: 0 0 4px 0;
  font-size: 16px;
  font-weight: 600;
  color: var(--it-text);
}

.it-empty__desc {
  margin: 0;
  font-size: var(--it-font-size-body);
  color: var(--it-text-secondary);
}
</style>
