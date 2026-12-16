<template>
  <div class="it-shell">
    <!-- Mobile top header -->
    <header class="it-mobile-bar">
      <router-link :to="navConfig.homePath" class="it-mobile-bar__brand">
        <span class="it-brand-mark" aria-hidden="true"></span>
        <span>ExamPortal</span>
        <span class="it-mobile-bar__role">{{ navConfig.roleLabel }}</span>
      </router-link>

      <button
        type="button"
        class="it-mobile-toggle"
        :aria-expanded="mobileMenuOpen"
        aria-label="Toggle navigation menu"
        @click="mobileMenuOpen = !mobileMenuOpen"
      >
        <svg v-if="!mobileMenuOpen" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
          <line x1="3" y1="6" x2="21" y2="6" />
          <line x1="3" y1="12" x2="21" y2="12" />
          <line x1="3" y1="18" x2="21" y2="18" />
        </svg>
        <svg v-else width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
          <line x1="18" y1="6" x2="6" y2="18" />
          <line x1="6" y1="6" x2="18" y2="18" />
        </svg>
        <span>{{ mobileMenuOpen ? 'Close' : 'Menu' }}</span>
      </button>
    </header>

    <!-- Mobile backdrop -->
    <div
      v-if="mobileMenuOpen"
      class="it-backdrop"
      @click="mobileMenuOpen = false"
    ></div>

    <!-- Shared Teal Sidebar -->
    <aside
      class="it-sidebar"
      :class="{ 'is-open': mobileMenuOpen }"
      aria-label="Portal navigation"
    >
      <div class="it-sidebar__top">
        <router-link :to="navConfig.homePath" class="it-sidebar__brand">
          <span class="it-brand-mark" aria-hidden="true"></span>
          <div class="it-sidebar__brand-text">
            <span class="it-sidebar__title">ExamPortal</span>
            <span class="it-sidebar__role">{{ navConfig.roleLabel }}</span>
          </div>
        </router-link>
      </div>

      <nav class="it-sidebar__nav">
        <router-link
          v-for="item in navConfig.items"
          :key="item.to"
          :to="item.to"
          class="it-nav-link"
          :class="{ 'is-active': isRouteActive(item.to) }"
          @click="mobileMenuOpen = false"
        >
          <span class="it-nav-link__marker" aria-hidden="true"></span>
          <span class="it-nav-link__label">{{ item.label }}</span>
        </router-link>
      </nav>

      <div class="it-sidebar__footer">
        <div v-if="currentUser" class="it-user-meta">
          <div class="it-user-meta__name">{{ currentUser.name || 'Portal User' }}</div>
          <div v-if="currentUser.email" class="it-user-meta__email">{{ currentUser.email }}</div>
        </div>

        <button
          type="button"
          class="it-logout-btn"
          @click="handleLogout"
        >
          Logout
        </button>
      </div>
    </aside>

    <!-- Main Content Area -->
    <main class="it-main">
      <div class="it-content">
        <slot />
      </div>
    </main>
  </div>
</template>

<script setup>
import { ref, computed, watch, onMounted, onUnmounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { currentUser, logout } from '@/stores/auth'
import { ROLE_NAVIGATION } from '@/config/navigation'

const props = defineProps({
  role: {
    type: String,
    default: ''
  }
})

const route = useRoute()
const router = useRouter()
const mobileMenuOpen = ref(false)

const activeRole = computed(() => {
  return props.role || currentUser.value?.role || 'admin'
})

const navConfig = computed(() => {
  return ROLE_NAVIGATION[activeRole.value] || ROLE_NAVIGATION.admin
})

function isRouteActive(targetPath) {
  return route.path === targetPath || route.path.startsWith(`${targetPath}/`)
}

function handleLogout() {
  mobileMenuOpen.value = false
  logout()
  router.push('/login')
}

function handleEscape(event) {
  if (event.key === 'Escape' && mobileMenuOpen.value) {
    mobileMenuOpen.value = false
  }
}

watch(() => route.fullPath, () => {
  mobileMenuOpen.value = false
})

onMounted(() => {
  window.addEventListener('keydown', handleEscape)
})

onUnmounted(() => {
  window.removeEventListener('keydown', handleEscape)
})
</script>

<style scoped>
.it-shell {
  min-height: 100vh;
  display: flex;
  background-color: var(--it-bg);
  color: var(--it-text);
}

.it-sidebar {
  position: fixed;
  top: 0;
  left: 0;
  bottom: 0;
  width: var(--it-sidebar-width);
  background-color: var(--it-primary);
  color: var(--it-text-on-teal);
  display: flex;
  flex-direction: column;
  z-index: 40;
  border-right: 1px solid rgba(255, 255, 255, 0.08);
}

.it-sidebar__top {
  padding: var(--it-space-3) var(--it-space-2);
  border-bottom: 1px solid rgba(255, 255, 255, 0.12);
}

.it-sidebar__brand {
  display: flex;
  align-items: center;
  gap: var(--it-space-2);
  color: var(--it-text-on-teal);
  text-decoration: none;
}

.it-brand-mark {
  width: 8px;
  height: 24px;
  border-radius: 4px;
  background-color: var(--it-accent);
  flex-shrink: 0;
}

.it-sidebar__brand-text {
  display: flex;
  flex-direction: column;
  min-width: 0;
}

.it-sidebar__title {
  font-size: 16px;
  font-weight: 700;
  line-height: 1.2;
  color: var(--it-text-on-teal);
}

.it-sidebar__role {
  font-size: 12px;
  font-weight: 500;
  color: var(--it-text-on-teal-muted);
  margin-top: 2px;
}

.it-sidebar__nav {
  flex: 1;
  overflow-y: auto;
  padding: var(--it-space-2) var(--it-space-1);
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.it-nav-link {
  position: relative;
  display: flex;
  align-items: center;
  gap: var(--it-space-1);
  min-height: 40px;
  padding: var(--it-space-1) var(--it-space-2);
  border-radius: var(--it-radius);
  color: var(--it-text-on-teal-muted);
  font-size: var(--it-font-size-body);
  font-weight: 500;
  text-decoration: none;
  transition: background-color 0.15s ease, color 0.15s ease;
}

.it-nav-link:hover {
  background-color: rgba(255, 255, 255, 0.08);
  color: var(--it-text-on-teal);
}

.it-nav-link__marker {
  width: 4px;
  height: 16px;
  border-radius: 2px;
  background-color: transparent;
  flex-shrink: 0;
}

.it-nav-link.is-active {
  background-color: var(--it-primary-hover);
  color: var(--it-text-on-teal);
  font-weight: 600;
}

.it-nav-link.is-active .it-nav-link__marker {
  background-color: var(--it-accent);
}

.it-sidebar__footer {
  padding: var(--it-space-2);
  border-top: 1px solid rgba(255, 255, 255, 0.12);
  display: flex;
  flex-direction: column;
  gap: var(--it-space-2);
}

.it-user-meta {
  min-width: 0;
}

.it-user-meta__name {
  font-size: var(--it-font-size-body);
  font-weight: 600;
  color: var(--it-text-on-teal);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.it-user-meta__email {
  font-size: 12px;
  color: var(--it-text-on-teal-muted);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.it-logout-btn {
  width: 100%;
  min-height: 40px;
  padding: var(--it-space-1) var(--it-space-2);
  border-radius: var(--it-radius);
  border: 1px solid rgba(255, 255, 255, 0.24);
  background-color: transparent;
  color: var(--it-text-on-teal);
  font-size: var(--it-font-size-body);
  font-weight: 500;
  cursor: pointer;
  transition: background-color 0.15s ease, border-color 0.15s ease;
}

.it-logout-btn:hover {
  background-color: var(--it-primary-hover);
  border-color: rgba(255, 255, 255, 0.4);
}

.it-main {
  flex: 1;
  min-width: 0;
  margin-left: var(--it-sidebar-width);
  padding: var(--it-space-4);
}

.it-content {
  max-width: 1200px;
  margin: 0 auto;
  display: flex;
  flex-direction: column;
  gap: var(--it-space-3);
}

.it-mobile-bar {
  display: none;
}

.it-backdrop {
  display: none;
}

@media (max-width: 991px) {
  .it-shell {
    flex-direction: column;
  }

  .it-mobile-bar {
    position: sticky;
    top: 0;
    z-index: 30;
    height: var(--it-topbar-height);
    padding: 0 var(--it-space-2);
    background-color: var(--it-primary);
    color: var(--it-text-on-teal);
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: var(--it-space-2);
  }

  .it-mobile-bar__brand {
    display: flex;
    align-items: center;
    gap: var(--it-space-1);
    color: var(--it-text-on-teal);
    font-weight: 700;
    font-size: 16px;
    text-decoration: none;
  }

  .it-mobile-bar__role {
    font-size: 12px;
    font-weight: 500;
    color: var(--it-text-on-teal-muted);
    padding-left: var(--it-space-1);
    border-left: 1px solid rgba(255, 255, 255, 0.24);
  }

  .it-mobile-toggle {
    display: inline-flex;
    align-items: center;
    gap: var(--it-space-1);
    min-height: 32px;
    padding: 0 var(--it-space-2);
    border-radius: var(--it-radius);
    border: 1px solid rgba(255, 255, 255, 0.28);
    background-color: transparent;
    color: var(--it-text-on-teal);
    font-size: var(--it-font-size-body);
    font-weight: 500;
    cursor: pointer;
  }

  .it-backdrop {
    display: block;
    position: fixed;
    inset: 0;
    background-color: rgba(31, 35, 40, 0.45);
    z-index: 35;
  }

  .it-sidebar {
    transform: translateX(-100%);
    transition: transform 0.2s ease;
  }

  .it-sidebar.is-open {
    transform: translateX(0);
  }

  .it-main {
    margin-left: 0;
    padding: var(--it-space-2);
  }
}
</style>
