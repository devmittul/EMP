<template>
  <span class="it-badge" :class="`it-badge--${variant}`">
    <slot>{{ label }}</slot>
  </span>
</template>

<script setup>
defineProps({
  label: {
    type: [String, Number],
    default: ''
  },
  variant: {
    type: String,
    default: 'neutral',
    validator: (val) => ['success', 'danger', 'teal', 'neutral'].includes(val)
  }
})
</script>

<style scoped>
.it-badge {
  display: inline-flex;
  align-items: center;
  min-height: 24px;
  padding: 0 var(--it-space-1);
  border-radius: var(--it-radius);
  font-size: 12px;
  font-weight: 600;
  line-height: 1.25;
  white-space: nowrap;
  text-transform: capitalize;
  border: 1px solid var(--it-border);
}

.it-badge--success {
  background-color: var(--it-success-soft);
  border-color: var(--it-success-border);
  color: var(--it-success);
}

.it-badge--danger {
  background-color: var(--it-danger-soft);
  border-color: var(--it-danger-border);
  color: var(--it-danger);
}

.it-badge--teal {
  background-color: var(--it-primary-soft);
  border-color: var(--it-primary-border);
  color: var(--it-primary);
}

.it-badge--neutral {
  background-color: var(--it-neutral-soft);
  border-color: var(--it-border);
  color: var(--it-text-secondary);
}
</style>
