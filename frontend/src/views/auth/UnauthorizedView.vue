<template>
  <div class="it-unauth">
    <div class="it-unauth__card">
      <StatusBadge label="Access Denied" variant="danger" />
      <h1 class="it-page-title">403 — Unauthorized Access</h1>
      <p class="it-text-secondary it-mb-0">
        You do not have permission to access this page.
      </p>
      <div class="it-actions it-mt-2">
        <router-link to="/login" class="it-btn it-btn--primary">
          Go to Login
        </router-link>
        <router-link to="/" class="it-btn it-btn--secondary">
          Back to Home
        </router-link>
      </div>
    </div>
  </div>
</template>

<script setup>
import StatusBadge from '@/components/common/StatusBadge.vue'
</script>

<style scoped>
.it-unauth {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: var(--it-space-3) var(--it-space-2);
  background-color: var(--it-bg);
}

.it-unauth__card {
  max-width: 440px;
  width: 100%;
  background-color: var(--it-surface);
  border: 1px solid var(--it-border);
  border-radius: var(--it-radius);
  padding: var(--it-space-4);
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  gap: var(--it-space-2);
}
</style>
