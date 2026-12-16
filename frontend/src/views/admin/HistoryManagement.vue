<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { accessToken } from '@/stores/auth'
import PortalLayout from '@/components/layout/PortalLayout.vue'
import PageHeader from '@/components/common/PageHeader.vue'
import DataCard from '@/components/common/DataCard.vue'
import StatusBadge from '@/components/common/StatusBadge.vue'
import AlertBanner from '@/components/common/AlertBanner.vue'
import EmptyState from '@/components/common/EmptyState.vue'
import LoadingState from '@/components/common/LoadingState.vue'
import { apiUrl } from '@/config/api'

const router = useRouter()

const bookings = ref([])
const examinations = ref([])

const loading = ref(false)
const errorMessage = ref('')

const fetchHistory = async () => {
  loading.value = true
  errorMessage.value = ''

  try {
    const response = await fetch(apiUrl('/api/admin/history'), {
      method: 'GET',
      headers: {
        Authorization: `Bearer ${accessToken.value}`
      }
    })

    const data = await response.json()

    if (!response.ok) {
      throw new Error(data.message || 'Failed to fetch history')
    }

    bookings.value = data.bookings
    examinations.value = data.examinations
  } catch (error) {
    errorMessage.value = error.message
  } finally {
    loading.value = false
  }
}

const formatDate = (date) => {
  return new Date(`${date}T00:00:00`).toLocaleDateString()
}

const formatDateTime = (dateTime) => {
  return new Date(dateTime).toLocaleString()
}

function getBookingVariant(status) {
  const value = (status || '').toLowerCase()
  if (value === 'confirmed') return 'success'
  if (value === 'cancelled') return 'danger'
  return 'neutral'
}

onMounted(() => {
  fetchHistory()
})
</script>

<template>
  <PortalLayout role="admin">
    <PageHeader
      title="Historical Records"
      description="View previous examination and booking records."
    >
      <template #actions>
        <button
          type="button"
          class="it-btn it-btn--secondary"
          @click="router.push('/admin/dashboard')"
        >
          Back to Dashboard
        </button>

        <button
          type="button"
          class="it-btn it-btn--primary"
          :disabled="loading"
          @click="fetchHistory"
        >
          {{ loading ? 'Refreshing...' : 'Refresh' }}
        </button>
      </template>
    </PageHeader>

    <AlertBanner type="danger" :message="errorMessage" />

    <DataCard v-if="loading">
      <LoadingState message="Loading historical records..." />
    </DataCard>

    <template v-else>
      <DataCard title="Booking History" flush>
        <template #header-actions>
          <StatusBadge :label="`${bookings.length} Records`" variant="neutral" />
        </template>

        <div v-if="bookings.length > 0" class="it-table-wrap">
          <table class="it-table">
            <thead>
              <tr>
                <th>Booking ID</th>
                <th>Student</th>
                <th>Examination</th>
                <th>Course</th>
                <th>Slot ID</th>
                <th>Examiner</th>
                <th>Exam Date</th>
                <th>Time</th>
                <th>Booking Date</th>
                <th>Status</th>
                <th>Evaluation</th>
              </tr>
            </thead>

            <tbody>
              <tr v-for="booking in bookings" :key="booking.booking_id">
                <td class="it-cell-strong">#{{ booking.booking_id }}</td>

                <td>
                  <span class="it-cell-strong">{{ booking.student_name }}</span>
                  <span class="it-cell-sub">ID: {{ booking.student_id }}</span>
                </td>

                <td>
                  <span>{{ booking.examination_name }}</span>
                  <span class="it-cell-sub">ID: {{ booking.examination_id }}</span>
                </td>

                <td>{{ booking.course_name }}</td>
                <td>{{ booking.slot_id }}</td>
                <td>{{ booking.examiner_name }}</td>
                <td class="it-cell-nowrap">{{ formatDate(booking.date) }}</td>
                <td class="it-cell-nowrap">{{ booking.start_time }} - {{ booking.end_time }}</td>
                <td class="it-cell-nowrap">{{ formatDateTime(booking.booking_date) }}</td>
                <td>
                  <StatusBadge
                    :label="booking.booking_status"
                    :variant="getBookingVariant(booking.booking_status)"
                  />
                </td>
                <td>
                  <span class="it-cell-strong">{{ booking.evaluation_status }}</span>
                  <span
                    v-if="booking.total_marks !== null && booking.total_marks !== undefined"
                    class="it-cell-sub"
                  >
                    Marks: {{ booking.total_marks }}
                  </span>
                  <span v-if="booking.evaluated_by" class="it-cell-sub">
                    By: {{ booking.evaluated_by }}
                  </span>
                </td>
              </tr>
            </tbody>
          </table>
        </div>

        <EmptyState
          v-else
          title="No Booking Records Found"
          description="Historical booking records will appear here."
        />
      </DataCard>

      <DataCard title="Examination History" flush>
        <template #header-actions>
          <StatusBadge :label="`${examinations.length} Records`" variant="neutral" />
        </template>

        <div v-if="examinations.length > 0" class="it-table-wrap">
          <table class="it-table">
            <thead>
              <tr>
                <th>Examination ID</th>
                <th>Examination Name</th>
                <th>Course Name</th>
                <th>Examination Type</th>
                <th>Status</th>
              </tr>
            </thead>

            <tbody>
              <tr v-for="exam in examinations" :key="exam.id">
                <td class="it-cell-strong">#{{ exam.id }}</td>
                <td class="it-cell-strong">{{ exam.name }}</td>
                <td>{{ exam.course_name }}</td>
                <td>
                  <StatusBadge :label="exam.type" variant="teal" />
                </td>
                <td>
                  <StatusBadge
                    :label="exam.status"
                    :variant="exam.status?.toLowerCase() === 'completed' ? 'success' : 'neutral'"
                  />
                </td>
              </tr>
            </tbody>
          </table>
        </div>

        <EmptyState
          v-else
          title="No Examination Records Found"
          description="Historical examination records will appear here."
        />
      </DataCard>
    </template>
  </PortalLayout>
</template>
