<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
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
const loading = ref(true)
const error = ref('')

const fetchBookings = async () => {
  loading.value = true
  error.value = ''

  try {
    const token = localStorage.getItem('access_token')

    const response = await fetch(
      apiUrl('/api/examiner/bookings'),
      {
        method: 'GET',
        headers: {
          Authorization: `Bearer ${token}`
        }
      }
    )

    const data = await response.json()

    if (!response.ok) {
      throw new Error(data.message || 'Failed to fetch bookings')
    }

    bookings.value = data.bookings
  } catch (err) {
    error.value = err.message
  } finally {
    loading.value = false
  }
}

const evaluateStudent = (bookingId) => {
  router.push(`/examiner/evaluate/${bookingId}`)
}

function getBookingVariant(status) {
  const value = (status || '').toLowerCase()
  if (value === 'completed') return 'success'
  if (value === 'cancelled') return 'danger'
  if (value === 'booked') return 'teal'
  return 'neutral'
}

onMounted(fetchBookings)
</script>

<template>
  <PortalLayout role="examiner">
    <PageHeader
      title="Booked Students"
      description="Students booked into your examination slots."
    >
      <template #actions>
        <button
          type="button"
          class="it-btn it-btn--primary"
          :disabled="loading"
          @click="fetchBookings"
        >
          {{ loading ? 'Refreshing...' : 'Refresh' }}
        </button>
      </template>
    </PageHeader>

    <DataCard v-if="loading">
      <LoadingState message="Loading booked students..." />
    </DataCard>

    <div v-else-if="error" class="it-stack-2">
      <AlertBanner type="danger" :message="error" />
      <div>
        <button type="button" class="it-btn it-btn--secondary" @click="fetchBookings">
          Retry
        </button>
      </div>
    </div>

    <DataCard v-else-if="bookings.length === 0">
      <EmptyState
        title="No Booked Students"
        description="Students have not booked your examination slots yet."
      />
    </DataCard>

    <DataCard v-else title="Student Booking Records" flush>
      <template #header-actions>
        <StatusBadge :label="`${bookings.length} Bookings`" variant="neutral" />
      </template>

      <div class="it-table-wrap">
        <table class="it-table">
          <thead>
            <tr>
              <th>Booking ID</th>
              <th>Student</th>
              <th>Email</th>
              <th>Examination</th>
              <th>Slot Date</th>
              <th>Slot Time</th>
              <th>Booking Status</th>
              <th>Evaluation Status</th>
              <th>Action</th>
            </tr>
          </thead>

          <tbody>
            <tr v-for="booking in bookings" :key="booking.booking_id">
              <td class="it-cell-strong">#{{ booking.booking_id }}</td>
              <td class="it-cell-strong">{{ booking.student_name }}</td>
              <td>{{ booking.student_email }}</td>
              <td>{{ booking.examination_name }}</td>
              <td class="it-cell-nowrap">{{ booking.slot_date }}</td>
              <td class="it-cell-nowrap">
                {{ booking.start_time }} - {{ booking.end_time }}
              </td>
              <td>
                <StatusBadge
                  :label="booking.booking_status"
                  :variant="getBookingVariant(booking.booking_status)"
                />
              </td>
              <td>
                <StatusBadge
                  :label="booking.evaluation_status"
                  :variant="booking.evaluation_status === 'Completed' ? 'success' : 'teal'"
                />
              </td>
              <td>
                <button
                  v-if="
                    booking.evaluation_status === 'Pending' &&
                    !['cancelled', 'completed'].includes(booking.booking_status.toLowerCase())
                  "
                  type="button"
                  class="it-btn it-btn--secondary it-btn--sm"
                  @click="evaluateStudent(booking.booking_id)"
                >
                  Evaluate
                </button>

                <StatusBadge
                  v-else-if="booking.evaluation_status === 'Completed'"
                  label="Evaluated"
                  variant="success"
                />

                <span v-else class="it-text-secondary">Not available</span>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </DataCard>
  </PortalLayout>
</template>
