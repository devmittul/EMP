<template>
  <div class="it-auth-page">
    <div class="it-auth-container">
      <div class="it-auth-card">
        <div class="it-auth-card__header">
          <div class="it-auth-brand">
            <span class="it-auth-brand__mark" aria-hidden="true"></span>
            <span class="it-auth-brand__name">ExamPortal</span>
          </div>
          <p class="it-auth-card__subtitle">Create your student account</p>
        </div>

        <div class="it-auth-card__body">
          <h1 class="it-page-title it-mb-3">Student Registration</h1>

          <form class="it-stack-2" @submit.prevent="handleRegister">
            <div class="it-field">
              <label for="name" class="it-label">Full Name</label>
              <input
                id="name"
                type="text"
                v-model="name"
                class="it-input"
                placeholder="Enter your name"
                required
              >
            </div>

            <div class="it-field">
              <label for="email" class="it-label">Email Address</label>
              <input
                id="email"
                type="email"
                v-model="email"
                class="it-input"
                placeholder="Enter your email"
                required
              >
            </div>

            <div class="it-field">
              <label for="password" class="it-label">Password</label>
              <input
                id="password"
                type="password"
                v-model="password"
                class="it-input"
                placeholder="Create a password"
                required
              >
            </div>

            <AlertBanner type="danger" :message="errorMessage" />
            <AlertBanner type="success" :message="successMessage" />

            <button type="submit" class="it-btn it-btn--primary it-btn--block it-mt-2">
              Create Account
            </button>
          </form>

          <p class="it-auth-footer-text">
            Already registered?
            <RouterLink to="/login" class="it-auth-link">
              Login here
            </RouterLink>
          </p>
        </div>
      </div>

      <div class="it-auth-back">
        <RouterLink to="/" class="it-text-secondary">
          ← Back to Home
        </RouterLink>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import AlertBanner from '@/components/common/AlertBanner.vue'
import { apiUrl } from '@/config/api'

const name = ref('')
const email = ref('')
const password = ref('')
const errorMessage = ref('')
const successMessage = ref('')

async function handleRegister() {
  errorMessage.value = ''
  successMessage.value = ''

  if (!name.value || !email.value || !password.value) {
    errorMessage.value = 'All fields Are Required'
    return
  }

  try {
    const response = await fetch(apiUrl('/api/register'), {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({
        name: name.value,
        email: email.value,
        password: password.value
      })
    })

    const data = await response.json()

    if (!response.ok) {
      errorMessage.value = data.message
      return
    }

    successMessage.value = data.message

    name.value = ''
    email.value = ''
    password.value = ''
  } catch (error) {
    errorMessage.value = 'Unable to connect to the server'
    console.error(error)
  }
}
</script>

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

.it-auth-footer-text {
  margin: var(--it-space-3) 0 0 0;
  text-align: center;
  color: var(--it-text-secondary);
}

.it-auth-link {
  font-weight: 600;
  color: var(--it-primary);
}

.it-auth-back {
  margin-top: var(--it-space-2);
  text-align: center;
}
</style>
