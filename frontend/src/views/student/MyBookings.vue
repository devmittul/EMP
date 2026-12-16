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
const successMessage = ref('')
const cancellingBookingId = ref(null)

function getHeaders() {
  return {
    Authorization: `Bearer ${localStorage.getItem('access_token')}`
  }
}

async function fetchBookings() {
  loading.value = true
  errorMessage.value = ''

  try {
    const response = await fetch(`${API_URL}/bookings`, {
      method: 'GET',
      headers: getHeaders()
    })

    const data = await response.json()

    if (!response.ok) {
      throw new Error(data.message || 'Failed to load bookings')
    }

    bookings.value = (data.bookings || []).filter((booking) => {
      const status = (booking.status || '').trim().toLowerCase()
      const examStatus = (booking.examination_status || '').trim().toLowerCase()
      return (
        status !== 'cancelled' &&
        status !== 'completed' &&
        examStatus !== 'completed'
      )
    })
  } catch (error) {
    errorMessage.value = error.message
  } finally {
    loading.value = false
  }
}

async function cancelBooking(bookingId) {
  const confirmed = window.confirm(
    'Are you sure you want to cancel this examination booking?'
  )

  if (!confirmed) {
    return
  }

  cancellingBookingId.value = bookingId
  errorMessage.value = ''
  successMessage.value = ''

  try {
    const response = await fetch(
      `${API_URL}/bookings/${bookingId}/cancel`,
      {
        method: 'PUT',
        headers: getHeaders()
      }
    )

    const data = await response.json()

    if (!response.ok) {
      throw new Error(data.error || data.message || 'Cancellation failed')
    }

    successMessage.value = data.message
    await fetchBookings()
  } catch (error) {
    errorMessage.value = error.message
  } finally {
    cancellingBookingId.value = null
  }
}

function getStatusVariant(status) {
  const value = (status || '').toLowerCase()
  if (value === 'completed') return 'success'
  if (value === 'cancelled') return 'danger'
  if (value === 'booked') return 'teal'
  return 'neutral'
}

onMounted(fetchBookings)
</script>

<template>
  <PortalLayout role="student">
    <PageHeader
      title="My Bookings"
      description="View and manage your examination bookings."
    >
      <template #actions>
        <router-link to="/student/examinations" class="it-btn it-btn--primary">
          Browse Examinations
        </router-link>
      </template>
    </PageHeader>

    <AlertBanner type="success" :message="successMessage" />
    <AlertBanner type="danger" :message="errorMessage" />

    <DataCard v-if="loading">
      <LoadingState message="Loading your bookings..." />
    </DataCard>

    <DataCard v-else-if="bookings.length === 0">
      <EmptyState
        title="No Bookings Found"
        description="You have no active examination bookings at the moment."
      />
    </DataCard>

    <DataCard v-else title="Active Bookings" flush>
      <template #header-actions>
        <StatusBadge :label="`${bookings.length} Bookings`" variant="neutral" />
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
              <th>Status</th>
              <th>Action</th>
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
                  :variant="getStatusVariant(booking.status)"
                />
              </td>
              <td>
                <button
                  v-if="booking.can_cancel"
                  type="button"
                  class="it-btn it-btn--danger it-btn--sm"
                  :disabled="cancellingBookingId === booking.id"
                  @click="cancelBooking(booking.id)"
                >
                  {{ cancellingBookingId === booking.id ? 'Cancelling...' : 'Cancel' }}
                </button>

                <span v-else class="it-text-secondary">Not available</span>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </DataCard>
  </PortalLayout>
</template>
