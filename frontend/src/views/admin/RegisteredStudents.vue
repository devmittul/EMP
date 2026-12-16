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

const router = useRouter()

const examinations = ref([])
const registeredStudents = ref([])

const selectedExamId = ref('')
const search = ref('')

const loading = ref(false)
const errorMessage = ref('')
const successMessage = ref('')
const searched = ref(false)

async function fetchExaminations() {
  try {
    const response = await fetch('http://127.0.0.1:5000/api/admin/examinations', {
      headers: {
        Authorization: `Bearer ${accessToken.value}`
      }
    })

    const data = await response.json()

    if (!response.ok) {
      throw new Error(data.message || 'Failed to fetch examinations')
    }

    examinations.value = data.examinations || []
  } catch (error) {
    errorMessage.value = error.message
  }
}

async function fetchRegisteredStudents() {
  errorMessage.value = ''
  successMessage.value = ''
  searched.value = false
  loading.value = true

  try {
    const response = await fetch('http://127.0.0.1:5000/api/admin/registered-students', {
      headers: {
        Authorization: `Bearer ${accessToken.value}`
      }
    })

    const data = await response.json()

    if (!response.ok) {
      throw new Error(data.message || 'Failed to fetch registered students')
    }

    registeredStudents.value = data.registered_students || []
  } catch (error) {
    errorMessage.value = error.message
  } finally {
    loading.value = false
  }
}

async function searchStudents() {
  errorMessage.value = ''
  successMessage.value = ''
  registeredStudents.value = []
  searched.value = true
  loading.value = true

  try {
    const params = new URLSearchParams()

    if (selectedExamId.value) {
      params.append('exam_id', selectedExamId.value)
    }

    if (search.value.trim()) {
      params.append('search', search.value.trim())
    }

    const response = await fetch(
      `http://127.0.0.1:5000/api/admin/registered-students?${params.toString()}`,
      {
        headers: {
          Authorization: `Bearer ${accessToken.value}`
        }
      }
    )

    const data = await response.json()

    if (!response.ok) {
      throw new Error(data.message || 'Failed to fetch registered students')
    }

    registeredStudents.value = data.registered_students || []

    if (registeredStudents.value.length === 0) {
      successMessage.value = 'No registered students found.'
    }
  } catch (error) {
    errorMessage.value = error.message
  } finally {
    loading.value = false
  }
}

function clearSearch() {
  selectedExamId.value = ''
  search.value = ''
  registeredStudents.value = []
  errorMessage.value = ''
  successMessage.value = ''
  searched.value = false
  fetchRegisteredStudents()
}

function getBookingVariant(status) {
  const val = (status || '').toLowerCase()
  if (val === 'confirmed') return 'success'
  if (val === 'cancelled') return 'danger'
  if (val === 'pending') return 'teal'
  return 'neutral'
}

function closePage() {
  router.push('/admin/dashboard')
}

onMounted(() => {
  fetchExaminations()
  fetchRegisteredStudents()
})
</script>

<template>
  <PortalLayout role="admin">
    <PageHeader
      title="Registered Students"
      description="View students and their examination booking details."
    >
      <template #actions>
        <button type="button" class="it-btn it-btn--secondary" @click="closePage">
          Back to Dashboard
        </button>
      </template>
    </PageHeader>

    <DataCard title="Filter Students">
      <div class="it-form-grid">
        <div class="it-field it-col-6">
          <label for="exam" class="it-label">Select Examination</label>
          <select id="exam" class="it-select" v-model="selectedExamId">
            <option value="">All Examinations</option>
            <option v-for="exam in examinations" :key="exam.id" :value="exam.id">
              {{ exam.examination_name }}
            </option>
          </select>
        </div>

        <div class="it-field it-col-6">
          <label for="studentSearch" class="it-label">Search Student</label>
          <input
            id="studentSearch"
            type="text"
            class="it-input"
            v-model="search"
            placeholder="Enter student name or ID"
            @keyup.enter="searchStudents"
          >
        </div>
      </div>

      <div class="it-actions it-mt-2">
        <button type="button" class="it-btn it-btn--primary" @click="searchStudents">
          Search
        </button>
        <button type="button" class="it-btn it-btn--secondary" @click="clearSearch">
          Clear
        </button>
      </div>
    </DataCard>

    <AlertBanner type="danger" :message="errorMessage" />
    <AlertBanner
      v-if="successMessage && !loading && !errorMessage"
      type="info"
      :message="successMessage"
    />

    <DataCard title="Student Records" flush>
      <template #header-actions>
        <StatusBadge :label="`${registeredStudents.length} Students`" variant="neutral" />
      </template>

      <LoadingState v-if="loading" message="Loading registered students..." />

      <div v-else-if="registeredStudents.length > 0" class="it-table-wrap">
        <table class="it-table">
          <thead>
            <tr>
              <th>Student ID</th>
              <th>Student Name</th>
              <th>Email</th>
              <th>Examination</th>
              <th>Slot Date</th>
              <th>Start Time</th>
              <th>End Time</th>
              <th>Booking Status</th>
            </tr>
          </thead>

          <tbody>
            <template v-for="student in registeredStudents" :key="student.student_id">
              <tr v-if="student.bookings.length === 0">
                <td class="it-cell-strong">#{{ student.student_id }}</td>
                <td class="it-cell-strong">{{ student.student_name }}</td>
                <td>{{ student.email }}</td>
                <td colspan="4">
                  <span class="it-text-secondary">No examination booked</span>
                </td>
                <td>
                  <StatusBadge label="Not booked" variant="neutral" />
                </td>
              </tr>

              <tr v-for="booking in student.bookings" :key="`${student.student_id}-${booking.exam_id}`">
                <td class="it-cell-strong">#{{ student.student_id }}</td>
                <td class="it-cell-strong">{{ student.student_name }}</td>
                <td>{{ student.email }}</td>
                <td>{{ booking.examination_name }}</td>
                <td class="it-cell-nowrap">{{ booking.slot_booking_date }}</td>
                <td class="it-cell-nowrap">{{ booking.slot_start_time }}</td>
                <td class="it-cell-nowrap">{{ booking.slot_end_time }}</td>
                <td>
                  <StatusBadge
                    :label="booking.status"
                    :variant="getBookingVariant(booking.status)"
                  />
                </td>
              </tr>
            </template>
          </tbody>
        </table>
      </div>

      <EmptyState
        v-else
        title="No Registered Students Found"
        description="Student records will appear here."
      />
    </DataCard>
  </PortalLayout>
</template>
