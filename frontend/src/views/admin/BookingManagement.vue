<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { accessToken } from '@/stores/auth'
import PortalLayout from '@/components/layout/PortalLayout.vue'
import PageHeader from '@/components/common/PageHeader.vue'
import DataCard from '@/components/common/DataCard.vue'
import StatusBadge from '@/components/common/StatusBadge.vue'
import AlertBanner from '@/components/common/AlertBanner.vue'
import EmptyState from '@/components/common/EmptyState.vue'
import LoadingState from '@/components/common/LoadingState.vue'

const router = useRouter()

const search = ref('')
const bookings = ref([])
const slots = ref([])

const loading = ref(false)
const errorMessage = ref('')
const rescheduleMessage = ref('')
const rescheduleError = ref('')

const selectedBooking = ref(null)
const selectedSlotId = ref('')

async function fetchBookings() {
  loading.value = true
  errorMessage.value = ''

  try {
    const params = new URLSearchParams()
    if (search.value.trim()) {
      params.append('search', search.value.trim())
    }

    const response = await fetch(
      `http://127.0.0.1:5000/api/admin/bookings?${params.toString()}`,
      {
        method: 'GET',
        headers: {
          Authorization: `Bearer ${accessToken.value}`
        }
      }
    )

    const data = await response.json()

    if (!response.ok) {
      throw new Error(data.message || 'Failed to fetch bookings')
    }

    bookings.value = data.bookings
  } catch (error) {
    errorMessage.value = error.message
    bookings.value = []
  } finally {
    loading.value = false
  }
}

async function fetchSlots() {
  try {
    const response = await fetch('http://127.0.0.1:5000/api/admin/slots', {
      method: 'GET',
      headers: {
        Authorization: `Bearer ${accessToken.value}`
      }
    })

    const data = await response.json()

    if (!response.ok) {
      throw new Error(data.message || 'Failed to fetch slots')
    }

    slots.value = data.slots
  } catch (error) {
    errorMessage.value = error.message
  }
}

const availableSlots = computed(() => {
  if (!selectedBooking.value) {
    return []
  }

  return slots.value.filter(
    (slot) =>
      slot.examination_id === selectedBooking.value.examination_id &&
      slot.id !== selectedBooking.value.slot_id &&
      slot.available_seats > 0 &&
      !['full', 'cancelled', 'completed'].includes(slot.status.toLowerCase())
  )
})

function selectBooking(booking) {
  selectedBooking.value = booking
  selectedSlotId.value = ''
  rescheduleMessage.value = ''
  rescheduleError.value = ''
}

async function rescheduleBooking() {
  rescheduleMessage.value = ''
  rescheduleError.value = ''

  if (!selectedBooking.value || !selectedSlotId.value) {
    rescheduleError.value = 'Please select a new slot.'
    return
  }

  try {
    const response = await fetch(
      `http://127.0.0.1:5000/api/admin/bookings/${selectedBooking.value.booking_id}/reschedule`,
      {
        method: 'PUT',
        headers: {
          'Content-Type': 'application/json',
          Authorization: `Bearer ${accessToken.value}`
        },
        body: JSON.stringify({
          new_slot_id: Number(selectedSlotId.value)
        })
      }
    )

    const data = await response.json()

    if (!response.ok) {
      throw new Error(data.message || 'Rescheduling failed')
    }

    rescheduleMessage.value = data.message
    selectedBooking.value = null
    selectedSlotId.value = ''

    await fetchBookings()
    await fetchSlots()
  } catch (error) {
    rescheduleError.value = error.message
  }
}

function clearSearch() {
  search.value = ''
  fetchBookings()
}

function closePage() {
  router.push('/admin/dashboard')
}

function getStatusVariant(status) {
  const value = (status || '').toLowerCase()
  if (value === 'confirmed') return 'success'
  if (value === 'pending') return 'teal'
  if (value === 'cancelled') return 'danger'
  return 'neutral'
}

onMounted(() => {
  fetchBookings()
  fetchSlots()
})
</script>

<template>
  <PortalLayout role="admin">
    <PageHeader
      title="Booking Management"
      description="View, search and reschedule examination bookings."
    >
      <template #actions>
        <button type="button" class="it-btn it-btn--secondary" @click="closePage">
          Back to Dashboard
        </button>
      </template>
    </PageHeader>

    <DataCard title="Search Bookings">
      <div class="it-filter-bar">
        <input
          id="search"
          type="text"
          class="it-input it-filter-bar__grow"
          v-model="search"
          placeholder="Booking ID, Student ID or Student Name"
          @keyup.enter="fetchBookings"
        >
        <button
          type="button"
          class="it-btn"
          :class="selectedBooking ? 'it-btn--secondary' : 'it-btn--primary'"
          @click="fetchBookings"
        >
          Search
        </button>
        <button type="button" class="it-btn it-btn--secondary" @click="clearSearch">
          Clear
        </button>
      </div>
    </DataCard>

    <AlertBanner type="danger" :message="errorMessage" />
    <AlertBanner type="danger" :message="rescheduleError" />
    <AlertBanner type="success" :message="rescheduleMessage" />

    <DataCard title="All Bookings" flush>
      <template #header-actions>
        <StatusBadge :label="`${bookings.length} Bookings`" variant="neutral" />
      </template>

      <LoadingState v-if="loading" message="Loading bookings..." />

      <div v-else-if="bookings.length > 0" class="it-table-wrap">
        <table class="it-table">
          <thead>
            <tr>
              <th>Booking ID</th>
              <th>Student</th>
              <th>Examination</th>
              <th>Course ID</th>
              <th>Slot Date</th>
              <th>Time</th>
              <th>Booking Date</th>
              <th>Status</th>
              <th>Action</th>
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
                <span class="it-cell-sub">Exam ID: {{ booking.examination_id }}</span>
              </td>

              <td>{{ booking.course_id }}</td>
              <td class="it-cell-nowrap">{{ booking.slot_date }}</td>
              <td class="it-cell-nowrap">{{ booking.start_time }} - {{ booking.end_time }}</td>
              <td class="it-cell-nowrap">{{ booking.booking_date }}</td>
              <td>
                <StatusBadge
                  :label="booking.status"
                  :variant="getStatusVariant(booking.status)"
                />
              </td>
              <td>
                <button
                  type="button"
                  class="it-btn it-btn--secondary it-btn--sm"
                  :disabled="['cancelled', 'completed'].includes(booking.status.toLowerCase())"
                  @click="selectBooking(booking)"
                >
                  Reschedule
                </button>
              </td>
            </tr>
          </tbody>
        </table>
      </div>

      <EmptyState
        v-else
        title="No bookings found"
        description="Try searching with a different keyword."
      />
    </DataCard>

    <DataCard
      v-if="selectedBooking"
      :title="`Reschedule Booking #${selectedBooking.booking_id}`"
    >
      <div class="it-summary-grid">
        <div class="it-summary-item">
          <span class="it-text-meta">Student</span>
          <span class="it-cell-strong">{{ selectedBooking.student_name }}</span>
        </div>

        <div class="it-summary-item">
          <span class="it-text-meta">Examination</span>
          <span class="it-cell-strong">{{ selectedBooking.examination_name }}</span>
        </div>

        <div class="it-summary-item">
          <span class="it-text-meta">Current Slot</span>
          <span class="it-cell-strong">{{ selectedBooking.slot_date }}</span>
          <span class="it-text-meta">
            {{ selectedBooking.start_time }} - {{ selectedBooking.end_time }}
          </span>
        </div>
      </div>

      <hr class="it-divider">

      <div class="it-field">
        <label for="newSlot" class="it-label">Select New Slot</label>
        <select id="newSlot" class="it-select" v-model="selectedSlotId">
          <option value="" disabled>Select an available slot</option>
          <option v-for="slot in availableSlots" :key="slot.id" :value="slot.id">
            {{ slot.date }} | {{ slot.start_time }} - {{ slot.end_time }} | Available Seats: {{ slot.available_seats }}
          </option>
        </select>

        <small v-if="availableSlots.length === 0" class="it-text-danger">
          No eligible slots available for this examination.
        </small>
      </div>

      <div class="it-actions it-mt-3">
        <button
          type="button"
          class="it-btn it-btn--primary"
          :disabled="!selectedSlotId"
          @click="rescheduleBooking"
        >
          Confirm Reschedule
        </button>

        <button
          type="button"
          class="it-btn it-btn--secondary"
          @click="selectedBooking = null; selectedSlotId = ''"
        >
          Cancel
        </button>
      </div>
    </DataCard>
  </PortalLayout>
</template>

<style scoped>
.it-summary-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: var(--it-space-2);
}

.it-summary-item {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

@media (max-width: 767px) {
  .it-summary-grid {
    grid-template-columns: 1fr;
  }
}
</style>
