<template>
  <div class="it-page-header">
    <div class="it-page-header__text">
      <h1 class="it-page-title">{{ title }}</h1>
      <p v-if="description" class="it-page-header__desc">{{ description }}</p>
    </div>
    <div v-if="$slots.actions" class="it-page-header__actions">
      <slot name="actions" />
    </div>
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
.it-page-header {
  display: flex;
  flex-wrap: wrap;
  align-items: flex-start;
  justify-content: space-between;
  gap: var(--it-space-2);
}

.it-page-header__text {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.it-page-header__desc {
  margin: 0;
  color: var(--it-text-secondary);
  font-size: var(--it-font-size-body);
}

.it-page-header__actions {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: var(--it-space-1);
}
</style>
