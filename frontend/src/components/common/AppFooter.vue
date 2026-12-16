<template>
  <footer class="it-footer">
    <div class="it-footer__inner">
      <div class="it-footer__brand">
        <span class="it-footer__title">ExamPortal</span>
        <span class="it-text-secondary">Examination Management Portal V2</span>
      </div>

      <nav class="it-footer__links" aria-label="Footer navigation">
        <router-link to="/" class="it-footer__link">Home</router-link>
        <router-link to="/login" class="it-footer__link">Login</router-link>
        <router-link to="/register" class="it-footer__link">Register</router-link>
      </nav>

      <small class="it-text-meta">
        © {{ new Date().getFullYear() }} Examination Management Portal
      </small>
    </div>
  </footer>
</template>

<style scoped>
.it-footer {
  background-color: var(--it-surface);
  border-top: 1px solid var(--it-border);
  padding: var(--it-space-4) var(--it-space-3);
}

.it-footer__inner {
  max-width: 1200px;
  margin: 0 auto;
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: var(--it-space-2);
}

.it-footer__brand {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.it-footer__title {
  font-size: 16px;
  font-weight: 700;
  color: var(--it-text);
}

.it-footer__links {
  display: flex;
  flex-wrap: wrap;
  gap: var(--it-space-3);
}

.it-footer__link {
  font-size: var(--it-font-size-body);
  font-weight: 500;
  color: var(--it-text-secondary);
}

.it-footer__link:hover {
  color: var(--it-primary);
}
</style>
