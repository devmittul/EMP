<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { login } from '@/stores/auth'
import StatusBadge from '@/components/common/StatusBadge.vue'
import AlertBanner from '@/components/common/AlertBanner.vue'
import { apiUrl } from '@/config/api'

const router = useRouter()

const newPassword = ref('')
const confirmPassword = ref('')
const errorMessage = ref('')
const successMessage = ref('')

async function changePassword() {
  errorMessage.value = ''
  successMessage.value = ''

  if (newPassword.value !== confirmPassword.value) {
    errorMessage.value = 'Passwords do not match'
    return
  }

  try {
    const response = await fetch(
      apiUrl('/api/examiner/change-password'),
      {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          Authorization: `Bearer ${localStorage.getItem('access_token')}`
        },
        body: JSON.stringify({
          new_password: newPassword.value
        })
      }
    )

    const data = await response.json()

    if (!response.ok) {
      throw new Error(data.message || 'Failed to change password')
    }

    login(data.access_token, data.user)
    successMessage.value = data.message

    newPassword.value = ''
    confirmPassword.value = ''

    router.push('/examiner/dashboard')
  } catch (err) {
    errorMessage.value = err.message || 'Unable to connect to server'
  }
}
</script>

<template>
  <div class="it-auth-page">
    <div class="it-auth-container">
      <div class="it-auth-card">
        <div class="it-auth-card__header">
          <div class="it-auth-brand">
            <span class="it-auth-brand__mark" aria-hidden="true"></span>
            <span class="it-auth-brand__name">ExamPortal</span>
          </div>
          <p class="it-auth-card__subtitle">Examination Management Portal V2</p>
        </div>

        <div class="it-auth-card__body">
          <div class="it-mb-2">
            <StatusBadge label="Account Security" variant="teal" />
          </div>

          <h1 class="it-page-title it-mb-2">Change Your Password</h1>

          <p class="it-text-secondary it-mb-3">
            You must change your temporary password before accessing your examiner dashboard.
          </p>

          <form class="it-stack-2" @submit.prevent="changePassword">
            <div class="it-field">
              <label for="newPassword" class="it-label">New Password</label>
              <input
                id="newPassword"
                type="password"
                class="it-input"
                v-model="newPassword"
                placeholder="Enter new password"
                required
              >
            </div>

            <div class="it-field">
              <label for="confirmPassword" class="it-label">Confirm Password</label>
              <input
                id="confirmPassword"
                type="password"
                class="it-input"
                v-model="confirmPassword"
                placeholder="Confirm your new password"
                required
              >
            </div>

            <AlertBanner type="danger" :message="errorMessage" />
            <AlertBanner type="success" :message="successMessage" />

            <button type="submit" class="it-btn it-btn--primary it-btn--block it-mt-2">
              Change Password
            </button>
          </form>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.it-auth-page {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: var(--it-space-3) var(--it-space-2);
  background-color: var(--it-bg);
}

.it-auth-container {
  width: 100%;
  max-width: 440px;
}

.it-auth-card {
  background-color: var(--it-surface);
  border: 1px solid var(--it-border);
  border-radius: var(--it-radius);
  overflow: hidden;
}

.it-auth-card__header {
  background-color: var(--it-primary);
  color: var(--it-text-on-teal);
  padding: var(--it-space-3);
}

.it-auth-brand {
  display: flex;
  align-items: center;
  gap: var(--it-space-1);
}

.it-auth-brand__mark {
  width: 8px;
  height: 24px;
  border-radius: 4px;
  background-color: var(--it-accent);
}

.it-auth-brand__name {
  font-size: 18px;
  font-weight: 700;
}

.it-auth-card__subtitle {
  margin: 8px 0 0 0;
  font-size: var(--it-font-size-body);
  color: var(--it-text-on-teal-muted);
}

.it-auth-card__body {
  padding: var(--it-space-3);
}
</style>
