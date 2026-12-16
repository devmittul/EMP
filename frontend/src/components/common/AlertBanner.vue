<template>
  <div
    v-if="message"
    class="it-alert"
    :class="`it-alert--${type}`"
    role="alert"
  >
    <span class="it-alert__dot" aria-hidden="true"></span>
    <span class="it-alert__text">{{ message }}</span>
  </div>
</template>

<script setup>
defineProps({
  type: {
    type: String,
    default: 'info',
    validator: (val) => ['success', 'danger', 'info'].includes(val)
  },
  message: {
    type: String,
    default: ''
  }
})
</script>

<style scoped>
.it-alert {
  display: flex;
  align-items: center;
  gap: var(--it-space-1);
  padding: var(--it-space-2);
  border-radius: var(--it-radius);
  border: 1px solid var(--it-border);
  font-size: var(--it-font-size-body);
  line-height: 1.45;
}

.it-alert__dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  flex-shrink: 0;
}

.it-alert--success {
  background-color: var(--it-success-soft);
  border-color: var(--it-success-border);
  color: var(--it-success);
}

.it-alert--success .it-alert__dot {
  background-color: var(--it-success);
}

.it-alert--danger {
  background-color: var(--it-danger-soft);
  border-color: var(--it-danger-border);
  color: var(--it-danger);
}

.it-alert--danger .it-alert__dot {
  background-color: var(--it-danger);
}

.it-alert--info {
  background-color: var(--it-primary-soft);
  border-color: var(--it-primary-border);
  color: var(--it-primary);
}

.it-alert--info .it-alert__dot {
  background-color: var(--it-primary);
}
</style>
