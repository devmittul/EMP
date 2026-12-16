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

const router = useRouter()

const API_URL = 'http://127.0.0.1:5000'

const examinations = ref([])
const slots = ref([])

const loading = ref(true)
const saving = ref(false)
const error = ref('')
const success = ref('')

const editingSlotId = ref(null)

const form = ref({
  examination_id: '',
  date: '',
  start_time: '',
  end_time: '',
  max_student_capacity: 1
})

const getHeaders = () => ({
  'Content-Type': 'application/json',
  Authorization: `Bearer ${localStorage.getItem('access_token')}`
})

const fetchDashboard = async () => {
  loading.value = true
  error.value = ''

  try {
    const response = await fetch(
      `${API_URL}/api/examiner/dashboard`,
      {
        headers: getHeaders()
      }
    )

    const data = await response.json()

    if (!response.ok) {
      throw new Error(data.message || 'Failed to load examination data')
    }

    examinations.value = data.examinations || []
    slots.value = data.slots || []
  } catch (err) {
    error.value = err.message
  } finally {
    loading.value = false
  }
}

const resetForm = () => {
  editingSlotId.value = null

  form.value = {
    examination_id: '',
    date: '',
    start_time: '',
    end_time: '',
    max_student_capacity: 1
  }
}

const saveSlot = async () => {
  error.value = ''
  success.value = ''

  if (
    !form.value.date ||
    !form.value.start_time ||
    !form.value.end_time ||
    !form.value.max_student_capacity
  ) {
    error.value = 'Please fill in all slot details.'
    return
  }

  if (!editingSlotId.value && !form.value.examination_id) {
    error.value = 'Please select an examination.'
    return
  }

  if (form.value.start_time >= form.value.end_time) {
    error.value = 'End time must be after start time.'
    return
  }

  if (Number(form.value.max_student_capacity) <= 0) {
    error.value = 'Student capacity must be positive.'
    return
  }

  saving.value = true

  try {
    const isEditing = editingSlotId.value !== null

    const url = isEditing
      ? `${API_URL}/api/examiner/slots/${editingSlotId.value}`
      : `${API_URL}/api/examiner/examinations/${form.value.examination_id}/slots`

    const response = await fetch(url, {
      method: isEditing ? 'PUT' : 'POST',
      headers: getHeaders(),
      body: JSON.stringify({
        date: form.value.date,
        start_time: form.value.start_time,
        end_time: form.value.end_time,
        max_student_capacity: Number(form.value.max_student_capacity)
      })
    })

    const data = await response.json()

    if (!response.ok) {
      throw new Error(data.message || 'Unable to save slot')
    }

    success.value = data.message || 'Slot saved successfully.'

    resetForm()
    await fetchDashboard()
  } catch (err) {
    error.value = err.message
  } finally {
    saving.value = false
  }
}

const editSlot = (slot) => {
  error.value = ''
  success.value = ''

  editingSlotId.value = slot.id

  const examination = examinations.value.find(
    (exam) => exam.id === slot.examination_id || exam.examination_name === slot.examination_name
  )

  form.value = {
    examination_id: examination ? examination.id : '',
    date: slot.date,
    start_time: slot.start_time,
    end_time: slot.end_time,
    max_student_capacity: slot.max_student_capacity
  }

  window.scrollTo({
    top: 0,
    behavior: 'smooth'
  })
}

const deleteSlot = async (slotId) => {
  error.value = ''
  success.value = ''

  if (!window.confirm('Are you sure you want to delete this slot?')) {
    return
  }

  try {
    const response = await fetch(
      `${API_URL}/api/examiner/slots/${slotId}`,
      {
        method: 'DELETE',
        headers: getHeaders()
      }
    )

    const data = await response.json()

    if (!response.ok) {
      throw new Error(data.message || 'Unable to delete slot')
    }

    success.value = data.message || 'Slot deleted successfully.'

    if (editingSlotId.value === slotId) {
      resetForm()
    }

    await fetchDashboard()
  } catch (err) {
    error.value = err.message
  }
}

const formatDate = (date) => {
  if (!date) return '-'

  return new Date(`${date}T00:00:00`).toLocaleDateString()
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
      title="Examination Slot Management"
      description="Create and manage slots for your assigned examinations."
    >
      <template #actions>
        <button
          type="button"
          class="it-btn it-btn--secondary"
          @click="router.push('/examiner/dashboard')"
        >
          Back to Dashboard
        </button>
      </template>
    </PageHeader>

    <DataCard v-if="loading">
      <LoadingState message="Loading examination data..." />
    </DataCard>

    <template v-else>
      <AlertBanner type="danger" :message="error" />
      <AlertBanner type="success" :message="success" />

      <DataCard
        :title="editingSlotId ? 'Update Examination Slot' : 'Create Examination Slot'"
      >
        <form @submit.prevent="saveSlot">
          <div class="it-form-grid">
            <div v-if="!editingSlotId" class="it-field it-col-12">
              <label for="slotExam" class="it-label">Select Examination</label>
              <select
                id="slotExam"
                class="it-select"
                v-model="form.examination_id"
                required
              >
                <option value="" disabled>
                  Select an assigned examination
                </option>
                <option
                  v-for="exam in examinations"
                  :key="exam.id"
                  :value="exam.id"
                >
                  {{ exam.examination_name }}
                </option>
              </select>

              <small v-if="examinations.length === 0" class="it-text-danger">
                No examinations have been assigned to you.
              </small>
            </div>

            <div class="it-field it-col-6">
              <label for="slotDate" class="it-label">Slot Date</label>
              <input
                id="slotDate"
                type="date"
                class="it-input"
                v-model="form.date"
                required
              >
            </div>

            <div class="it-field it-col-6">
              <label for="slotCapacity" class="it-label">Maximum Student Capacity</label>
              <input
                id="slotCapacity"
                type="number"
                class="it-input"
                v-model.number="form.max_student_capacity"
                min="1"
                placeholder="Enter maximum capacity"
                required
              >
            </div>

            <div class="it-field it-col-6">
              <label for="slotStartTime" class="it-label">Start Time</label>
              <input
                id="slotStartTime"
                type="time"
                class="it-input"
                v-model="form.start_time"
                required
              >
            </div>

            <div class="it-field it-col-6">
              <label for="slotEndTime" class="it-label">End Time</label>
              <input
                id="slotEndTime"
                type="time"
                class="it-input"
                v-model="form.end_time"
                required
              >
            </div>
          </div>

          <div class="it-actions it-mt-3">
            <button
              type="submit"
              class="it-btn it-btn--primary"
              :disabled="saving || (!editingSlotId && examinations.length === 0)"
            >
              {{
                saving
                  ? 'Saving...'
                  : editingSlotId
                    ? 'Update Slot'
                    : 'Create Slot'
              }}
            </button>

            <button
              v-if="editingSlotId"
              type="button"
              class="it-btn it-btn--secondary"
              @click="resetForm"
            >
              Cancel Edit
            </button>
          </div>
        </form>
      </DataCard>

      <DataCard title="My Examination Slots" flush>
        <template #header-actions>
          <StatusBadge :label="`${slots.length} Slots`" variant="neutral" />
        </template>

        <EmptyState
          v-if="slots.length === 0"
          title="No Examination Slots Found"
          description="Create your first examination slot to get started."
        />

        <div v-else class="it-table-wrap">
          <table class="it-table">
            <thead>
              <tr>
                <th>Slot ID</th>
                <th>Examination</th>
                <th>Date</th>
                <th>Start Time</th>
                <th>End Time</th>
                <th>Capacity</th>
                <th>Booked</th>
                <th>Available</th>
                <th>Status</th>
                <th>Actions</th>
              </tr>
            </thead>

            <tbody>
              <tr v-for="slot in slots" :key="slot.id">
                <td class="it-cell-strong">#{{ slot.id }}</td>
                <td class="it-cell-strong">{{ slot.examination_name }}</td>
                <td class="it-cell-nowrap">{{ formatDate(slot.date) }}</td>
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
                <td>
                  <div class="it-actions">
                    <button
                      type="button"
                      class="it-btn it-btn--secondary it-btn--sm"
                      @click="editSlot(slot)"
                    >
                      Edit
                    </button>

                    <button
                      type="button"
                      class="it-btn it-btn--danger it-btn--sm"
                      @click="deleteSlot(slot.id)"
                    >
                      Delete
                    </button>
                  </div>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </DataCard>
    </template>
  </PortalLayout>
</template>
