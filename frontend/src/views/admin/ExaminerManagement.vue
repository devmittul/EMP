<script setup>
import { ref, onMounted } from 'vue'
import PortalLayout from '@/components/layout/PortalLayout.vue'
import PageHeader from '@/components/common/PageHeader.vue'
import DataCard from '@/components/common/DataCard.vue'
import StatusBadge from '@/components/common/StatusBadge.vue'
import AlertBanner from '@/components/common/AlertBanner.vue'
import EmptyState from '@/components/common/EmptyState.vue'
import LoadingState from '@/components/common/LoadingState.vue'
import { apiUrl } from '@/config/api'

const EXAMINER_API_URL = apiUrl('/api/admin/examiners')

const examiners = ref([])
const search = ref('')

const name = ref('')
const email = ref('')
const contactDetails = ref('')
const department = ref('')

const errorMessage = ref('')
const successMessage = ref('')
const loading = ref(false)

function getHeaders() {
  const token = localStorage.getItem('access_token')
  return {
    'Content-Type': 'application/json',
    Authorization: `Bearer ${token}`
  }
}

async function fetchExaminers() {
  loading.value = true
  errorMessage.value = ''

  try {
    const params = new URLSearchParams()
    if (search.value.trim()) {
      params.append('search', search.value.trim())
    }

    const response = await fetch(`${EXAMINER_API_URL}?${params.toString()}`, {
      method: 'GET',
      headers: getHeaders()
    })

    const data = await response.json()

    if (!response.ok) {
      throw new Error(data.message || 'Failed to fetch examiners')
    }

    examiners.value = data.examiners
  } catch (error) {
    errorMessage.value = error.message
  } finally {
    loading.value = false
  }
}

function resetForm() {
  name.value = ''
  email.value = ''
  contactDetails.value = ''
  department.value = ''
}

async function saveExaminer() {
  errorMessage.value = ''
  successMessage.value = ''

  const examinerData = {
    name: name.value,
    email: email.value,
    contact_details: contactDetails.value,
    department: department.value
  }

  try {
    const response = await fetch(EXAMINER_API_URL, {
      method: 'POST',
      headers: getHeaders(),
      body: JSON.stringify(examinerData)
    })

    const data = await response.json()

    if (!response.ok) {
      throw new Error(data.message || 'Failed to create examiner')
    }

    successMessage.value = data.message
    resetForm()
    await fetchExaminers()
  } catch (error) {
    errorMessage.value = error.message
  }
}

async function updateExaminerStatus(examinerId, action) {
  errorMessage.value = ''
  successMessage.value = ''

  try {
    const response = await fetch(`${EXAMINER_API_URL}/${examinerId}/${action}`, {
      method: 'PUT',
      headers: getHeaders()
    })

    const data = await response.json()

    if (!response.ok) {
      throw new Error(data.message || `Failed to ${action} examiner`)
    }

    successMessage.value = data.message
    await fetchExaminers()
  } catch (error) {
    errorMessage.value = error.message
  }
}

function activateExaminer(examinerId) {
  return updateExaminerStatus(examinerId, 'activate')
}

function deactivateExaminer(examinerId) {
  return updateExaminerStatus(examinerId, 'deactivate')
}

function clearSearch() {
  search.value = ''
  fetchExaminers()
}

onMounted(() => {
  fetchExaminers()
})
</script>

<template>
  <PortalLayout role="admin">
    <PageHeader
      title="Examiner Management"
      description="Create, activate, deactivate and manage examination examiners."
    />

    <AlertBanner type="success" :message="successMessage" />
    <AlertBanner type="danger" :message="errorMessage" />

    <DataCard title="Create Examiner">
      <form @submit.prevent="saveExaminer">
        <div class="it-form-grid">
          <div class="it-field it-col-6">
            <label for="examinerName" class="it-label">Examiner Name</label>
            <input
              id="examinerName"
              type="text"
              class="it-input"
              v-model="name"
              placeholder="Enter examiner name"
              required
            >
          </div>

          <div class="it-field it-col-6">
            <label for="examinerEmail" class="it-label">Email Address</label>
            <input
              id="examinerEmail"
              type="email"
              class="it-input"
              v-model="email"
              placeholder="Enter email address"
              required
            >
          </div>

          <div class="it-field it-col-6">
            <label for="examinerContact" class="it-label">Contact Details</label>
            <input
              id="examinerContact"
              type="text"
              class="it-input"
              v-model="contactDetails"
              placeholder="Enter contact details"
              required
            >
          </div>

          <div class="it-field it-col-6">
            <label for="examinerDept" class="it-label">Department</label>
            <input
              id="examinerDept"
              type="text"
              class="it-input"
              v-model="department"
              placeholder="Enter department"
              required
            >
          </div>
        </div>

        <div class="it-actions it-mt-3">
          <button type="submit" class="it-btn it-btn--primary">
            + Create Examiner
          </button>
        </div>
      </form>
    </DataCard>

    <DataCard title="All Examiners" flush>
      <template #header-actions>
        <StatusBadge :label="`${examiners.length} Examiners`" variant="neutral" />
      </template>

      <template #toolbar>
        <div class="it-filter-bar">
          <input
            type="text"
            class="it-input it-filter-bar__grow"
            v-model="search"
            placeholder="Search by examiner name or ID"
            @keyup.enter="fetchExaminers"
          >
          <button type="button" class="it-btn it-btn--secondary" @click="fetchExaminers">
            Search
          </button>
          <button type="button" class="it-btn it-btn--secondary" @click="clearSearch">
            Clear
          </button>
        </div>
      </template>

      <LoadingState v-if="loading" message="Loading examiners..." />

      <div v-else-if="examiners.length > 0" class="it-table-wrap">
        <table class="it-table">
          <thead>
            <tr>
              <th>ID</th>
              <th>Examiner Name</th>
              <th>Email</th>
              <th>Contact Details</th>
              <th>Department</th>
              <th>Status</th>
              <th>Actions</th>
            </tr>
          </thead>

          <tbody>
            <tr v-for="examiner in examiners" :key="examiner.id">
              <td class="it-cell-strong">#{{ examiner.id }}</td>
              <td class="it-cell-strong">{{ examiner.name }}</td>
              <td>{{ examiner.email }}</td>
              <td>{{ examiner.contact_details }}</td>
              <td>{{ examiner.department }}</td>
              <td>
                <StatusBadge
                  :label="examiner.status"
                  :variant="(examiner.status || '').toLowerCase() === 'active' ? 'success' : 'neutral'"
                />
              </td>
              <td>
                <button
                  v-if="(examiner.status || '').toLowerCase() === 'deactivated'"
                  type="button"
                  class="it-btn it-btn--secondary it-btn--sm"
                  @click="activateExaminer(examiner.id)"
                >
                  Activate
                </button>

                <button
                  v-if="(examiner.status || '').toLowerCase() === 'active'"
                  type="button"
                  class="it-btn it-btn--danger it-btn--sm"
                  @click="deactivateExaminer(examiner.id)"
                >
                  Deactivate
                </button>
              </td>
            </tr>
          </tbody>
        </table>
      </div>

      <EmptyState
        v-else
        title="No Examiners Found"
        description="Create an examiner to get started."
      />
    </DataCard>
  </PortalLayout>
</template>
