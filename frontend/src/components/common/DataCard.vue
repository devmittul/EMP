<template>
  <section class="it-card">
    <header v-if="title || $slots['header-actions']" class="it-card__header">
      <h2 v-if="title" class="it-section-title">{{ title }}</h2>
      <div v-if="$slots['header-actions']" class="it-card__header-actions">
        <slot name="header-actions" />
      </div>
    </header>

    <div v-if="$slots.toolbar" class="it-card__toolbar">
      <slot name="toolbar" />
    </div>

    <div :class="['it-card__body', { 'it-card__body--flush': flush }]">
      <slot />
    </div>
  </section>
</template>

<script setup>
defineProps({
  title: {
    type: String,
    default: ''
  },
  flush: {
    type: Boolean,
    default: false
  }
})
</script>

<style scoped>
.it-card {
  background-color: var(--it-surface);
  border: 1px solid var(--it-border);
  border-radius: var(--it-radius);
  overflow: hidden;
}

.it-card__header {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: var(--it-space-2);
  padding: var(--it-space-2) var(--it-space-3);
  border-bottom: 1px solid var(--it-border);
  background-color: var(--it-surface);
}

.it-card__header-actions {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: var(--it-space-1);
}

.it-card__toolbar {
  padding: var(--it-space-2) var(--it-space-3);
  border-bottom: 1px solid var(--it-border);
  background-color: var(--it-surface);
}

.it-card__body {
  padding: var(--it-space-3);
}

.it-card__body--flush {
  padding: 0;
}

@media (max-width: 767px) {
  .it-card__header,
  .it-card__toolbar,
  .it-card__body {
    padding: var(--it-space-2);
  }

  .it-card__body--flush {
    padding: 0;
  }
}
</style>
