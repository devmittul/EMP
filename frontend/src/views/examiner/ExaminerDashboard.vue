<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { logout as authLogout } from '@/stores/auth'
import PortalLayout from '@/components/layout/PortalLayout.vue'
import PageHeader from '@/components/common/PageHeader.vue'
import StatCard from '@/components/common/StatCard.vue'
import DataCard from '@/components/common/DataCard.vue'
import StatusBadge from '@/components/common/StatusBadge.vue'
import AlertBanner from '@/components/common/AlertBanner.vue'
import EmptyState from '@/components/common/EmptyState.vue'
import LoadingState from '@/components/common/LoadingState.vue'

const router = useRouter()

const API_URL = 'http://127.0.0.1:5000'

const dashboard = ref(null)
const loading = ref(true)
const error = ref('')
const completingExamId = ref(null)

const fetchDashboard = async () => {
  loading.value = true
  error.value = ''

  try {
    const token = localStorage.getItem('access_token')

    if (!token) {
      throw new Error('Please login again')
    }

    const response = await fetch(
      `${API_URL}/api/examiner/dashboard`,
      {
        headers: {
          Authorization: `Bearer ${token}`
        }
      }
    )

    const data = await response.json()

    if (!response.ok) {
      throw new Error(data.message || 'Failed to load dashboard')
    }

    dashboard.value = data
  } catch (err) {
    error.value = err.message
  } finally {
    loading.value = false
  }
}

const completeExamination = async (examId) => {
  const confirmed = window.confirm(
    'Are you sure you want to mark this examination as completed?'
  )

  if (!confirmed) {
    return
  }

  completingExamId.value = examId
  error.value = ''

  try {
    const token = localStorage.getItem('access_token')

    const response = await fetch(
      `${API_URL}/api/examiner/examinations/${examId}/complete`,
      {
        method: 'PUT',
        headers: {
          Authorization: `Bearer ${token}`
        }
      }
    )

    const data = await response.json()

    if (!response.ok) {
      throw new Error(data.message || 'Failed to complete examination')
    }

    window.alert(data.message)
    await fetchDashboard()
  } catch (err) {
    error.value = err.message
  } finally {
    completingExamId.value = null
  }
}

const logout = () => {
  authLogout()
  router.push('/login')
}

function getExamStatusVariant(status) {
  const value = (status || '').toLowerCase()
  if (value === 'completed') return 'success'
  if (value === 'booking open' || value === 'slot creation') return 'teal'
  return 'neutral'
}

function getSlotStatusVariant(status) {
  const value = (status || '').toLowerCase()
  if (value === 'available' || value === 'open') return 'success'
  if (value === 'full' || value === 'cancelled') return 'danger'
  return 'neutral'
}

onMounted(fetchDashboard)
</script>

<template>
  <PortalLayout role="examiner">
    <PageHeader
      title="Examiner Dashboard"
      description="Manage your examinations, slots and student evaluations."
    >
      <template #actions>
        <button
          type="button"
          class="it-btn it-btn--primary"
          :disabled="loading"
          @click="fetchDashboard"
        >
          {{ loading ? 'Refreshing...' : 'Refresh' }}
        </button>

        <button
          type="button"
          class="it-btn it-btn--danger"
          @click="logout"
        >
          Logout
        </button>
      </template>
    </PageHeader>

    <DataCard v-if="loading">
      <LoadingState message="Loading dashboard..." />
    </DataCard>

    <div v-else-if="error" class="it-stack-2">
      <AlertBanner type="danger" :message="error" />
      <div>
        <button type="button" class="it-btn it-btn--secondary" @click="fetchDashboard">
          Retry
        </button>
      </div>
    </div>

    <template v-else-if="dashboard">
      <section class="it-stack-2">
        <h2 class="it-section-title">Dashboard Statistics</h2>

        <div class="it-examiner-stats">
          <StatCard
            title="Total Examinations"
            :value="dashboard.statistics?.total_examinations ?? 0"
          />
          <StatCard
            title="Total Slots"
            :value="dashboard.statistics?.total_slots ?? 0"
          />
          <StatCard
            title="Total Students"
            :value="dashboard.statistics?.total_students ?? 0"
          />
          <StatCard
            title="Pending Evaluations"
            :value="dashboard.statistics?.pending_evaluations ?? 0"
          />
        </div>
      </section>

      <DataCard title="Assigned Examinations" flush>
        <template #header-actions>
          <div class="it-actions">
            <router-link
              to="/examiner/booked-students"
              class="it-btn it-btn--secondary it-btn--sm"
            >
              View Booked Students
            </router-link>

            <router-link
              to="/examiner/slots"
              class="it-btn it-btn--secondary it-btn--sm"
            >
              Manage Slots
            </router-link>
          </div>
        </template>

        <EmptyState
          v-if="!dashboard.examinations?.length"
          title="No Examinations Assigned"
          description="Assigned examinations will appear here."
        />

        <div v-else class="it-table-wrap">
          <table class="it-table">
            <thead>
              <tr>
                <th>ID</th>
                <th>Examination</th>
                <th>Course</th>
                <th>Type</th>
                <th>Duration</th>
                <th>Maximum Marks</th>
                <th>Status</th>
                <th>Action</th>
              </tr>
            </thead>

            <tbody>
              <tr v-for="exam in dashboard.examinations" :key="exam.id">
                <td class="it-cell-strong">#{{ exam.id }}</td>
                <td class="it-cell-strong">{{ exam.examination_name }}</td>
                <td>{{ exam.course_name }}</td>
                <td>
                  <StatusBadge :label="exam.examination_type" variant="teal" />
                </td>
                <td class="it-cell-nowrap">{{ exam.duration }} min</td>
                <td>{{ exam.maximum_marks }}</td>
                <td>
                  <StatusBadge
                    :label="exam.status"
                    :variant="getExamStatusVariant(exam.status)"
                  />
                </td>
                <td>
                  <button
                    v-if="exam.status?.toLowerCase() !== 'completed'"
                    type="button"
                    class="it-btn it-btn--secondary it-btn--sm"
                    :disabled="completingExamId === exam.id"
                    @click="completeExamination(exam.id)"
                  >
                    {{
                      completingExamId === exam.id
                        ? 'Completing...'
                        : 'Mark Completed'
                    }}
                  </button>

                  <StatusBadge v-else label="Completed" variant="success" />
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </DataCard>

      <DataCard title="Examination Slots" flush>
        <EmptyState
          v-if="!dashboard.slots?.length"
          title="No Examination Slots Found"
          description="Your created examination slots will appear here."
        />

        <div v-else class="it-table-wrap">
          <table class="it-table">
            <thead>
              <tr>
                <th>ID</th>
                <th>Examination</th>
                <th>Date</th>
                <th>Start Time</th>
                <th>End Time</th>
                <th>Capacity</th>
                <th>Booked Students</th>
                <th>Available Seats</th>
                <th>Status</th>
              </tr>
            </thead>

            <tbody>
              <tr v-for="slot in dashboard.slots" :key="slot.id">
                <td class="it-cell-strong">#{{ slot.id }}</td>
                <td class="it-cell-strong">{{ slot.examination_name }}</td>
                <td class="it-cell-nowrap">{{ slot.date }}</td>
                <td class="it-cell-nowrap">{{ slot.start_time }}</td>
                <td class="it-cell-nowrap">{{ slot.end_time }}</td>
                <td>{{ slot.max_student_capacity }}</td>
                <td>
                  <StatusBadge :label="`${slot.booked_students} booked`" variant="teal" />
                </td>
                <td>
                  <StatusBadge
                    :label="Number(slot.available_seats) > 0 ? `${slot.available_seats} available` : '0 seats (Full)'"
                    :variant="Number(slot.available_seats) > 0 ? 'success' : 'danger'"
                  />
                </td>
                <td>
                  <StatusBadge
                    :label="slot.status"
                    :variant="getSlotStatusVariant(slot.status)"
                  />
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </DataCard>
    </template>
  </PortalLayout>
</template>

<style scoped>
.it-examiner-stats {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: var(--it-space-2);
}

@media (max-width: 1024px) {
  .it-examiner-stats {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}

@media (max-width: 640px) {
  .it-examiner-stats {
    grid-template-columns: 1fr;
  }
}
</style>
