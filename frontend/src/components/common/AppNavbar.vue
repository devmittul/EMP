<template>
  <header class="it-navbar">
    <div class="it-navbar__inner">
      <router-link to="/" class="it-navbar__brand">
        <span class="it-navbar__mark" aria-hidden="true"></span>
        <span>ExamPortal</span>
      </router-link>

      <nav class="it-actions" aria-label="Primary navigation">
        <router-link to="/login" class="it-navbar__link">
          Login
        </router-link>
        <router-link to="/register" class="it-btn it-btn--primary it-btn--sm">
          Register
        </router-link>
      </nav>
    </div>
  </header>
</template>

<style scoped>
.it-navbar {
  background-color: #FAF8F4;
  border-bottom: 1px solid var(--it-border);
}

.it-navbar__inner {
  max-width: 1168px;
  margin: 0 auto;
  padding: 14px var(--it-space-3);
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: var(--it-space-2);
}

.it-navbar__brand {
  display: inline-flex;
  align-items: center;
  gap: var(--it-space-1);
  font-size: 18px;
  font-weight: 700;
  letter-spacing: -0.015em;
  color: var(--it-text);
  text-decoration: none;
}

.it-navbar__mark {
  width: 8px;
  height: 24px;
  border-radius: 4px;
  background-color: var(--it-accent);
}

.it-navbar__link {
  padding: var(--it-space-1) var(--it-space-2);
  font-size: var(--it-font-size-body);
  font-weight: 500;
  color: var(--it-text);
  border-radius: var(--it-radius);
  transition: background-color 0.15s ease, color 0.15s ease;
}

.it-navbar__link:hover {
  background-color: var(--it-surface-muted);
  color: var(--it-primary);
}

@media (max-width: 767px) {
  .it-navbar__inner {
    padding: var(--it-space-2);
  }
}
</style>
