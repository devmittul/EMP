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

const slots = ref([])
const loading = ref(false)
const errorMessage = ref('')

const fetchSlots = async () => {
  loading.value = true
  errorMessage.value = ''

  try {
    const response = await fetch(apiUrl('/api/admin/slots'), {
      method: 'GET',
      headers: {
        Authorization: `Bearer ${accessToken.value}`
      }
    })

    const data = await response.json()

    if (!response.ok) {
      throw new Error(data.message || 'Failed to fetch examination slots')
    }

    slots.value = data.slots
  } catch (error) {
    errorMessage.value = error.message
  } finally {
    loading.value = false
  }
}

const formatDate = (date) => {
  return new Date(`${date}T00:00:00`).toLocaleDateString()
}

function getSlotStatusVariant(status) {
  const value = (status || '').toLowerCase()
  if (value === 'available' || value === 'open') return 'success'
  if (value === 'full' || value === 'cancelled') return 'danger'
  return 'neutral'
}

onMounted(() => {
  fetchSlots()
})
</script>

<template>
  <PortalLayout role="admin">
    <PageHeader
      title="Examination Slot Management"
      description="View examination schedules, examiner assignments, and seat availability."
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
          @click="fetchSlots"
        >
          {{ loading ? 'Refreshing...' : 'Refresh' }}
        </button>
      </template>
    </PageHeader>

    <AlertBanner type="danger" :message="errorMessage" />

    <DataCard v-if="loading">
      <LoadingState message="Loading examination slots..." />
    </DataCard>

    <DataCard v-else-if="slots.length === 0">
      <EmptyState
        title="No Examination Slots Found"
        description="Examination slots will appear here once they are created."
      />
    </DataCard>

    <DataCard v-else title="All Examination Slots" flush>
      <template #header-actions>
        <StatusBadge :label="`${slots.length} Slots`" variant="neutral" />
      </template>

      <div class="it-table-wrap">
        <table class="it-table">
          <thead>
            <tr>
              <th>Slot ID</th>
              <th>Examination</th>
              <th>Examiner</th>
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
            <tr v-for="slot in slots" :key="slot.id">
              <td class="it-cell-strong">#{{ slot.id }}</td>
              <td class="it-cell-strong">{{ slot.examination_name }}</td>
              <td>{{ slot.examiner_name || 'Not assigned' }}</td>
              <td class="it-cell-nowrap">{{ formatDate(slot.date) }}</td>
              <td class="it-cell-nowrap">{{ slot.start_time }}</td>
              <td class="it-cell-nowrap">{{ slot.end_time }}</td>
              <td>{{ slot.max_student_capacity }}</td>
              <td>{{ slot.booked_students }}</td>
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
  </PortalLayout>
</template>
