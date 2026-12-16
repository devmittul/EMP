<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import PortalLayout from '@/components/layout/PortalLayout.vue'
import PageHeader from '@/components/common/PageHeader.vue'
import DataCard from '@/components/common/DataCard.vue'
import AlertBanner from '@/components/common/AlertBanner.vue'
import LoadingState from '@/components/common/LoadingState.vue'
import { apiUrl } from '@/config/api'

const router = useRouter()

const API_URL = apiUrl('/api/profile')

const profile = ref({
  name: '',
  email: '',
  role: ''
})

const currentPassword = ref('')
const newPassword = ref('')
const confirmPassword = ref('')

const loading = ref(true)
const savingProfile = ref(false)
const changingPassword = ref(false)

const successMessage = ref('')
const errorMessage = ref('')

function getHeaders() {
  return {
    'Content-Type': 'application/json',
    Authorization: `Bearer ${localStorage.getItem('access_token')}`
  }
}

async function fetchProfile() {
  loading.value = true
  errorMessage.value = ''

  try {
    const response = await fetch(API_URL, {
      method: 'GET',
      headers: getHeaders()
    })

    const data = await response.json()

    if (!response.ok) {
      throw new Error(data.message || 'Failed to load profile')
    }

    profile.value = data.user
  } catch (error) {
    errorMessage.value = error.message
  } finally {
    loading.value = false
  }
}

async function updateProfile() {
  successMessage.value = ''
  errorMessage.value = ''

  if (!profile.value.name.trim() || !profile.value.email.trim()) {
    errorMessage.value = 'Name and email are required.'
    return
  }

  savingProfile.value = true

  try {
    const response = await fetch(API_URL, {
      method: 'PUT',
      headers: getHeaders(),
      body: JSON.stringify({
        name: profile.value.name,
        email: profile.value.email
      })
    })

    const data = await response.json()

    if (!response.ok) {
      throw new Error(data.message || 'Profile update failed')
    }

    profile.value = data.user
    successMessage.value = data.message
  } catch (error) {
    errorMessage.value = error.message
  } finally {
    savingProfile.value = false
  }
}

async function changePassword() {
  successMessage.value = ''
  errorMessage.value = ''

  if (!currentPassword.value || !newPassword.value || !confirmPassword.value) {
    errorMessage.value = 'Please fill in all password fields.'
    return
  }

  if (newPassword.value !== confirmPassword.value) {
    errorMessage.value = 'New password and confirm password do not match.'
    return
  }

  changingPassword.value = true

  try {
    const response = await fetch(`${API_URL}/password`, {
      method: 'PUT',
      headers: getHeaders(),
      body: JSON.stringify({
        current_password: currentPassword.value,
        new_password: newPassword.value
      })
    })

    const data = await response.json()

    if (!response.ok) {
      throw new Error(data.message || 'Password change failed')
    }

    successMessage.value = data.message

    currentPassword.value = ''
    newPassword.value = ''
    confirmPassword.value = ''
  } catch (error) {
    errorMessage.value = error.message
  } finally {
    changingPassword.value = false
  }
}

onMounted(fetchProfile)
</script>

<template>
  <PortalLayout role="student">
    <PageHeader
      title="My Profile"
      description="View and update your account information."
    >
      <template #actions>
        <button
          type="button"
          class="it-btn it-btn--secondary"
          @click="router.push('/student/dashboard')"
        >
          Back to Dashboard
        </button>
      </template>
    </PageHeader>

    <AlertBanner type="success" :message="successMessage" />
    <AlertBanner type="danger" :message="errorMessage" />

    <DataCard v-if="loading">
      <LoadingState message="Loading profile..." />
    </DataCard>

    <div v-else class="it-profile-grid">
      <DataCard title="Personal Information">
        <form class="it-stack-2" @submit.prevent="updateProfile">
          <div class="it-field">
            <label for="profileName" class="it-label">Full Name</label>
            <input
              id="profileName"
              type="text"
              class="it-input"
              v-model="profile.name"
              required
            >
          </div>

          <div class="it-field">
            <label for="profileEmail" class="it-label">Email Address</label>
            <input
              id="profileEmail"
              type="email"
              class="it-input"
              v-model="profile.email"
              required
            >
          </div>

          <div class="it-field">
            <label for="profileRole" class="it-label">Account Role</label>
            <input
              id="profileRole"
              type="text"
              class="it-input"
              :value="profile.role"
              disabled
            >
            <span class="it-text-meta">
              Your account role cannot be changed here.
            </span>
          </div>

          <div class="it-actions it-mt-2">
            <button
              type="submit"
              class="it-btn it-btn--primary"
              :disabled="savingProfile"
            >
              {{ savingProfile ? 'Saving...' : 'Update Profile' }}
            </button>
          </div>
        </form>
      </DataCard>

      <DataCard title="Change Password">
        <form class="it-stack-2" @submit.prevent="changePassword">
          <div class="it-field">
            <label for="currentPassword" class="it-label">Current Password</label>
            <input
              id="currentPassword"
              type="password"
              class="it-input"
              v-model="currentPassword"
              autocomplete="current-password"
              required
            >
          </div>

          <div class="it-field">
            <label for="newPassword" class="it-label">New Password</label>
            <input
              id="newPassword"
              type="password"
              class="it-input"
              v-model="newPassword"
              autocomplete="new-password"
              minlength="1"
              required
            >
          </div>

          <div class="it-field">
            <label for="confirmPassword" class="it-label">Confirm New Password</label>
            <input
              id="confirmPassword"
              type="password"
              class="it-input"
              v-model="confirmPassword"
              autocomplete="new-password"
              minlength="1"
              required
            >
          </div>

          <div class="it-actions it-mt-2">
            <button
              type="submit"
              class="it-btn it-btn--secondary"
              :disabled="changingPassword"
            >
              {{ changingPassword ? 'Changing...' : 'Change Password' }}
            </button>
          </div>
        </form>
      </DataCard>
    </div>
  </PortalLayout>
</template>

<style scoped>
.it-profile-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: var(--it-space-3);
  align-items: start;
}

@media (max-width: 991px) {
  .it-profile-grid {
    grid-template-columns: 1fr;
  }
}
</style>
