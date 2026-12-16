<template>
  <div class="it-loading" role="status" aria-live="polite">
    <span class="it-loading__spinner" aria-hidden="true"></span>
    <span class="it-loading__text">{{ message }}</span>
  </div>
</template>

<script setup>
defineProps({
  message: {
    type: String,
    default: 'Loading...'
  }
})
</script>

<style scoped>
.it-loading {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: var(--it-space-2);
  padding: var(--it-space-6) var(--it-space-3);
}

.it-loading__spinner {
  width: 24px;
  height: 24px;
  border-radius: 50%;
  border: 2px solid var(--it-border);
  border-top-color: var(--it-primary);
  animation: it-spin 0.75s linear infinite;
}

.it-loading__text {
  font-size: var(--it-font-size-body);
  color: var(--it-text-secondary);
}

@keyframes it-spin {
  to {
    transform: rotate(360deg);
  }
}
</style>
