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

const API_URL = apiUrl('/api/student')

const bookings = ref([])
const loading = ref(true)
const errorMessage = ref('')

function getHeaders() {
  return {
    Authorization: `Bearer ${localStorage.getItem('access_token')}`
  }
}

async function fetchHistory() {
  loading.value = true
  errorMessage.value = ''

  try {
    const response = await fetch(`${API_URL}/bookings`, {
      method: 'GET',
      headers: getHeaders()
    })

    const data = await response.json()

    if (!response.ok) {
      throw new Error(data.message || 'Failed to load examination history')
    }

    bookings.value = data.bookings
  } catch (error) {
    errorMessage.value = error.message
  } finally {
    loading.value = false
  }
}

function getBookingVariant(status) {
  const value = (status || '').toLowerCase()
  if (value === 'completed') return 'success'
  if (value === 'cancelled') return 'danger'
  if (value === 'booked') return 'teal'
  return 'neutral'
}

function getExamVariant(status) {
  const value = (status || '').toLowerCase()
  if (value === 'completed') return 'success'
  if (value === 'booking open') return 'teal'
  return 'neutral'
}

onMounted(fetchHistory)
</script>

<template>
  <PortalLayout role="student">
    <PageHeader
      title="Examination History"
      description="View all your examination bookings and their current status."
    >
      <template #actions>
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
      <LoadingState message="Loading examination history..." />
    </DataCard>

    <DataCard v-else-if="bookings.length === 0">
      <EmptyState
        title="No Examination History"
        description="Your examination bookings will appear here."
      />
    </DataCard>

    <DataCard v-else title="All Bookings" flush>
      <template #header-actions>
        <StatusBadge :label="`${bookings.length} Records`" variant="neutral" />
      </template>

      <div class="it-table-wrap">
        <table class="it-table">
          <thead>
            <tr>
              <th>Examination</th>
              <th>Course</th>
              <th>Date</th>
              <th>Time</th>
              <th>Examiner</th>
              <th>Booking Status</th>
              <th>Examination Status</th>
            </tr>
          </thead>

          <tbody>
            <tr v-for="booking in bookings" :key="booking.id">
              <td class="it-cell-strong">{{ booking.examination_name }}</td>
              <td>{{ booking.course_name }}</td>
              <td class="it-cell-nowrap">{{ booking.date }}</td>
              <td class="it-cell-nowrap">
                {{ booking.start_time }} - {{ booking.end_time }}
              </td>
              <td>{{ booking.examiner_name || 'Not assigned' }}</td>
              <td>
                <StatusBadge
                  :label="booking.status"
                  :variant="getBookingVariant(booking.status)"
                />
              </td>
              <td>
                <StatusBadge
                  :label="booking.examination_status"
                  :variant="getExamVariant(booking.examination_status)"
                />
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </DataCard>
  </PortalLayout>
</template>
