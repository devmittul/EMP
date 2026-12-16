<template>
  <div class="it-stat-card">
    <span class="it-stat-card__label">{{ title }}</span>
    <span class="it-stat-card__value">{{ value ?? 0 }}</span>
  </div>
</template>

<script setup>
defineProps({
  title: {
    type: String,
    required: true
  },
  value: {
    type: [Number, String],
    default: 0
  }
})
</script>

<style scoped>
.it-stat-card {
  background-color: var(--it-surface);
  border: 1px solid var(--it-border);
  border-radius: var(--it-radius);
  padding: var(--it-space-3);
  display: flex;
  flex-direction: column;
  gap: var(--it-space-1);
  height: 100%;
}

.it-stat-card__label {
  font-size: var(--it-font-size-body);
  font-weight: 500;
  color: var(--it-text-secondary);
}

.it-stat-card__value {
  font-size: 28px;
  font-weight: 700;
  line-height: 1.2;
  color: var(--it-primary);
  font-variant-numeric: tabular-nums;
}
</style>
