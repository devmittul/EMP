<script setup>
import { ref, onMounted } from 'vue'
import { logout } from '@/stores/auth'
import { useRouter } from 'vue-router'
import PortalLayout from '@/components/layout/PortalLayout.vue'
import PageHeader from '@/components/common/PageHeader.vue'
import StatCard from '@/components/common/StatCard.vue'
import DataCard from '@/components/common/DataCard.vue'
import StatusBadge from '@/components/common/StatusBadge.vue'
import AlertBanner from '@/components/common/AlertBanner.vue'
import EmptyState from '@/components/common/EmptyState.vue'
import LoadingState from '@/components/common/LoadingState.vue'
import { apiUrl } from '@/config/api'

const router = useRouter()

const API_URL = apiUrl('/api/student')

const student = ref({})

const statistics = ref({
  available_examinations: 0,
  available_slots: 0,
  upcoming_examinations: 0,
  booked_slots: 0,
  published_results: 0
})

const upcomingExaminations = ref([])

const errorMessage = ref('')
const exportMessage = ref('')

const exportTaskId = ref(
  localStorage.getItem('student_csv_export_task_id') || ''
)

const loading = ref(true)

function getHeaders() {
  return {
    Authorization: `Bearer ${localStorage.getItem('access_token')}`
  }
}

async function fetchDashboard() {
  try {
    const response = await fetch(`${API_URL}/dashboard`, {
      method: 'GET',
      headers: getHeaders()
    })

    const data = await response.json()

    if (!response.ok) {
      throw new Error(data.message || 'Failed to load dashboard')
    }

    student.value = data.student
    statistics.value = data.statistics
    upcomingExaminations.value = data.upcoming_examinations || []
  } catch (error) {
    errorMessage.value = error.message
  } finally {
    loading.value = false
  }
}

async function requestCsvExport() {
  try {
    errorMessage.value = ''
    exportMessage.value = ''

    const response = await fetch(`${API_URL}/export`, {
      method: 'POST',
      headers: getHeaders()
    })

    const data = await response.json()

    if (!response.ok) {
      throw new Error(data.message || 'Failed to request CSV export')
    }

    exportTaskId.value = data.task_id
    localStorage.setItem('student_csv_export_task_id', data.task_id)

    exportMessage.value =
      'Your export request has been received! ' +
      'Once your examination history CSV is ready, ' +
      'we will notify you by email. You can safely leave this page.'
  } catch (error) {
    errorMessage.value = error.message
  }
}

async function downloadCsvExport() {
  try {
    errorMessage.value = ''
    exportMessage.value = ''

    if (!exportTaskId.value) {
      throw new Error('Please request a CSV export first.')
    }

    const statusResponse = await fetch(
      `${API_URL}/export/${exportTaskId.value}`,
      {
        method: 'GET',
        headers: getHeaders()
      }
    )

    const statusData = await statusResponse.json()

    if (!statusResponse.ok) {
      throw new Error(statusData.message || 'Unable to check export')
    }

    if (statusData.status === 'FAILURE') {
      throw new Error(
        statusData.message || 'CSV export failed. Please request a new export.'
      )
    }

    if (statusData.status !== 'SUCCESS') {
      exportMessage.value =
        'Your export is still being prepared. ' +
        'We will notify you by email when it is ready.'
      return
    }

    const downloadResponse = await fetch(
      `${API_URL}/export/${exportTaskId.value}/download`,
      {
        method: 'GET',
        headers: getHeaders()
      }
    )

    if (!downloadResponse.ok) {
      throw new Error('Unable to download CSV file.')
    }

    const blob = await downloadResponse.blob()
    const downloadUrl = URL.createObjectURL(blob)

    const link = document.createElement('a')
    link.href = downloadUrl
    link.download = 'examination_history.csv'

    document.body.appendChild(link)
    link.click()
    link.remove()

    setTimeout(() => {
      URL.revokeObjectURL(downloadUrl)
    }, 1000)

    exportMessage.value = 'Your CSV download has started!'
  } catch (error) {
    errorMessage.value = error.message
  }
}

function getBookingVariant(status) {
  const value = (status || '').toLowerCase()
  if (value === 'completed') return 'success'
  if (value === 'cancelled') return 'danger'
  if (value === 'booked') return 'teal'
  return 'neutral'
}

function handleLogout() {
  logout()
  router.push('/login')
}

onMounted(fetchDashboard)
</script>

<template>
  <PortalLayout role="student">
    <PageHeader
      title="Student Dashboard"
      :description="`Welcome, ${student.name || 'Student'}! Here's your examination overview.`"
    >
      <template #actions>
        <button
          type="button"
          class="it-btn it-btn--danger"
          @click="handleLogout"
        >
          Logout
        </button>
      </template>
    </PageHeader>

    <AlertBanner type="danger" :message="errorMessage" />

    <DataCard v-if="loading">
      <LoadingState message="Loading your dashboard..." />
    </DataCard>

    <template v-else>
      <section class="it-stack-2">
        <h2 class="it-section-title">Examination Overview</h2>

        <div class="it-student-stats">
          <StatCard
            title="Available Examinations"
            :value="statistics.available_examinations"
          />
          <StatCard
            title="Available Slots"
            :value="statistics.available_slots"
          />
          <StatCard
            title="Upcoming Examinations"
            :value="statistics.upcoming_examinations"
          />
          <StatCard
            title="Booked Slots"
            :value="statistics.booked_slots"
          />
          <StatCard
            title="Published Results"
            :value="statistics.published_results"
          />
        </div>
      </section>

      <div class="it-dashboard-grid">
        <DataCard title="Upcoming Examinations" flush>
          <template #header-actions>
            <router-link
              to="/student/bookings"
              class="it-btn it-btn--secondary it-btn--sm"
            >
              View All Bookings
            </router-link>
          </template>

          <EmptyState
            v-if="upcomingExaminations.length === 0"
            title="No Upcoming Examinations"
            description="Your next scheduled examination slots will appear here."
          />

          <div v-else class="it-table-wrap">
            <table class="it-table">
              <thead>
                <tr>
                  <th>Examination</th>
                  <th>Schedule</th>
                  <th>Examiner</th>
                  <th>Status</th>
                </tr>
              </thead>

              <tbody>
                <tr
                  v-for="item in upcomingExaminations"
                  :key="item.booking_id"
                >
                  <td>
                    <span class="it-cell-strong">{{ item.examination_name }}</span>
                    <span class="it-cell-sub">{{ item.course_name }}</span>
                  </td>

                  <td class="it-cell-nowrap">
                    <span class="it-cell-strong">{{ item.date }}</span>
                    <span class="it-cell-sub">
                      {{ item.start_time }} - {{ item.end_time }}
                    </span>
                  </td>

                  <td>{{ item.examiner_name || 'Not assigned' }}</td>

                  <td>
                    <StatusBadge
                      :label="item.booking_status"
                      :variant="getBookingVariant(item.booking_status)"
                    />
                  </td>
                </tr>
              </tbody>
            </table>
          </div>
        </DataCard>

        <DataCard title="Export Examination History">
          <p class="it-text-secondary it-mb-2">
            Request a CSV copy of your examination history and published results.
          </p>

          <div class="it-actions it-actions--stack">
            <button
              type="button"
              class="it-btn it-btn--primary it-btn--block"
              @click="requestCsvExport"
            >
              Export CSV
            </button>

            <button
              v-if="exportTaskId"
              type="button"
              class="it-btn it-btn--secondary it-btn--block"
              @click="downloadCsvExport"
            >
              Download CSV
            </button>
          </div>

          <AlertBanner
            v-if="exportMessage"
            type="success"
            :message="exportMessage"
            class="it-mt-2"
          />
        </DataCard>
      </div>
    </template>
  </PortalLayout>
</template>

<style scoped>
.it-student-stats {
  display: grid;
  grid-template-columns: repeat(5, minmax(0, 1fr));
  gap: var(--it-space-2);
}

.it-dashboard-grid {
  display: grid;
  grid-template-columns: minmax(0, 2fr) minmax(280px, 1fr);
  gap: var(--it-space-3);
  align-items: start;
}

@media (max-width: 1199px) {
  .it-student-stats {
    grid-template-columns: repeat(3, minmax(0, 1fr));
  }
}

@media (max-width: 991px) {
  .it-dashboard-grid {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 640px) {
  .it-student-stats {
    grid-template-columns: 1fr;
  }
}
</style>
