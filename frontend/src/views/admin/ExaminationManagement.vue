<script setup>
import { ref, onMounted } from 'vue'
import PortalLayout from '@/components/layout/PortalLayout.vue'
import PageHeader from '@/components/common/PageHeader.vue'
import DataCard from '@/components/common/DataCard.vue'
import StatusBadge from '@/components/common/StatusBadge.vue'
import AlertBanner from '@/components/common/AlertBanner.vue'
import EmptyState from '@/components/common/EmptyState.vue'
import LoadingState from '@/components/common/LoadingState.vue'

const COURSE_API_URL = 'http://127.0.0.1:5000/api/admin/courses'
const EXAM_API_URL = 'http://127.0.0.1:5000/api/admin/examinations'
const EXAMINER_API_URL = 'http://127.0.0.1:5000/api/admin/examiners'

const examiners = ref([])
const examinations = ref([])
const courses = ref([])

const showForm = ref(false)
const editingId = ref(null)
const editingStatus = ref('')
const currentExaminerName = ref('')
const originalExaminerId = ref('')

const loading = ref(false)
const errorMessage = ref('')
const successMessage = ref('')

const search = ref('')

const emptyForm = () => ({
  course_id: '',
  examination_name: '',
  instructions: '',
  examination_type: '',
  duration: '',
  maximum_marks: '',
  slot_creation_start: '',
  slot_creation_end: '',
  slot_booking_start: '',
  slot_booking_end: '',
  examiner_id: ''
})

const form = ref(emptyForm())

function getHeaders() {
  const token = localStorage.getItem('access_token')
  return {
    'Content-Type': 'application/json',
    Authorization: `Bearer ${token}`
  }
}

async function fetchCourses() {
  try {
    const response = await fetch(COURSE_API_URL, {
      method: 'GET',
      headers: getHeaders()
    })

    const data = await response.json()

    if (!response.ok) {
      throw new Error(data.message || 'Failed to load courses')
    }

    courses.value = data.courses
  } catch (error) {
    errorMessage.value = error.message
  }
}

async function fetchExaminations() {
  try {
    loading.value = true

    const params = new URLSearchParams()
    if (search.value.trim()) {
      params.append('search', search.value.trim())
    }

    const response = await fetch(`${EXAM_API_URL}?${params.toString()}`, {
      headers: getHeaders()
    })

    const data = await response.json()

    if (!response.ok) {
      throw new Error(data.message || 'Failed to load examinations')
    }

    examinations.value = data.examinations
  } catch (error) {
    errorMessage.value = error.message
  } finally {
    loading.value = false
  }
}

async function fetchExaminers() {
  try {
    const response = await fetch(EXAMINER_API_URL, {
      headers: getHeaders()
    })

    const data = await response.json()

    if (!response.ok) {
      throw new Error(data.message || 'Failed to fetch examiners')
    }

    examiners.value = data.examiners.filter(
      (examiner) => (examiner.status || '').toLowerCase() === 'active'
    )
  } catch (error) {
    errorMessage.value = error.message
  }
}

function clearSearch() {
  search.value = ''
  fetchExaminations()
}

function openCreateForm() {
  editingId.value = null
  editingStatus.value = ''
  currentExaminerName.value = ''
  originalExaminerId.value = ''
  form.value = emptyForm()
  errorMessage.value = ''
  successMessage.value = ''
  showForm.value = true
}

function editExamination(examination) {
  editingId.value = examination.id
  editingStatus.value = examination.status || ''
  currentExaminerName.value = examination.examiner_name || 'Not assigned'
  originalExaminerId.value = examination.examiner_id || ''

  form.value = {
    course_id: examination.course_id,
    examination_name: examination.examination_name,
    instructions: examination.instructions || '',
    examination_type: examination.examination_type,
    duration: examination.duration,
    maximum_marks: examination.maximum_marks,
    slot_creation_start: examination.slot_creation_start.slice(0, 16),
    slot_creation_end: examination.slot_creation_end.slice(0, 16),
    slot_booking_start: examination.slot_booking_start.slice(0, 16),
    slot_booking_end: examination.slot_booking_end.slice(0, 16),
    examiner_id: examination.examiner_id || ''
  }

  errorMessage.value = ''
  successMessage.value = ''
  showForm.value = true
}

function closeForm() {
  editingId.value = null
  editingStatus.value = ''
  currentExaminerName.value = ''
  originalExaminerId.value = ''
  showForm.value = false
  form.value = emptyForm()
}

async function saveExamination() {
  try {
    errorMessage.value = ''
    successMessage.value = ''

    const courseId = Number(form.value.course_id)
    const examinerId = Number(form.value.examiner_id)
    const duration = Number(form.value.duration)
    const maximumMarks = Number(form.value.maximum_marks)

    if (!courseId || !form.value.examination_name.trim() || !form.value.examination_type) {
      throw new Error('Please fill in course, examination name, and type')
    }

    if (!examinerId) {
      throw new Error('Please select an active examiner')
    }

    if (!Number.isInteger(duration) || duration <= 0 || !Number.isInteger(maximumMarks) || maximumMarks <= 0) {
      throw new Error('Duration and maximum marks must be positive whole numbers')
    }

    const creationStart = new Date(form.value.slot_creation_start)
    const creationEnd = new Date(form.value.slot_creation_end)
    const bookingStart = new Date(form.value.slot_booking_start)
    const bookingEnd = new Date(form.value.slot_booking_end)

    if (creationStart >= creationEnd) {
      throw new Error('Slot creation start must be before its end')
    }

    if (bookingStart >= bookingEnd) {
      throw new Error('Slot booking start must be before its end')
    }

    if (bookingStart <= creationEnd) {
      throw new Error('Student booking must start after the slot creation period ends')
    }

    const isEditing = editingId.value !== null
    if (
      isEditing &&
      editingStatus.value.toLowerCase() === 'completed' &&
      examinerId !== Number(originalExaminerId.value)
    ) {
      throw new Error('Cannot reassign examiner for a completed examination')
    }

    const payload = {
      ...form.value,
      examination_name: form.value.examination_name.trim(),
      course_id: courseId,
      examiner_id: examinerId,
      duration,
      maximum_marks: maximumMarks
    }

    const url = isEditing ? `${EXAM_API_URL}/${editingId.value}` : EXAM_API_URL

    const response = await fetch(url, {
      method: isEditing ? 'PUT' : 'POST',
      headers: getHeaders(),
      body: JSON.stringify(payload)
    })

    const data = await response.json()

    if (!response.ok) {
      throw new Error(data.message || 'Failed to save examination')
    }

    successMessage.value = data.message || 'Examination saved successfully'
    closeForm()
    await fetchExaminations()
  } catch (error) {
    errorMessage.value = error.message
  }
}

async function deleteExamination(examId) {
  const confirmed = window.confirm('Are you sure you want to delete this examination?')
  if (!confirmed) {
    return
  }

  try {
    errorMessage.value = ''
    successMessage.value = ''

    const response = await fetch(`${EXAM_API_URL}/${examId}`, {
      method: 'DELETE',
      headers: getHeaders()
    })

    const data = await response.json()

    if (!response.ok) {
      throw new Error(data.message || 'Failed to delete examination')
    }

    successMessage.value = data.message || 'Examination deleted successfully'
    await fetchExaminations()
  } catch (error) {
    errorMessage.value = error.message
  }
}

async function updateSlotCreation(examId, isOpen) {
  try {
    errorMessage.value = ''
    successMessage.value = ''

    const response = await fetch(`${EXAM_API_URL}/${examId}/slot-creation`, {
      method: 'PUT',
      headers: getHeaders(),
      body: JSON.stringify({ is_open: isOpen })
    })

    const data = await response.json()

    if (!response.ok) {
      throw new Error(data.message || 'Failed to update slot creation')
    }

    successMessage.value = data.message
    await fetchExaminations()
  } catch (error) {
    errorMessage.value = error.message
  }
}

async function updateBooking(examId, isOpen) {
  try {
    errorMessage.value = ''
    successMessage.value = ''

    const response = await fetch(`${EXAM_API_URL}/${examId}/booking`, {
      method: 'PUT',
      headers: getHeaders(),
      body: JSON.stringify({ is_open: isOpen })
    })

    const data = await response.json()

    if (!response.ok) {
      throw new Error(data.message || 'Failed to update student booking')
    }

    successMessage.value = data.message
    await fetchExaminations()
  } catch (error) {
    errorMessage.value = error.message
  }
}

async function publishResults(examId) {
  try {
    errorMessage.value = ''
    successMessage.value = ''

    const response = await fetch(`${EXAM_API_URL}/${examId}/publish-results`, {
      method: 'PUT',
      headers: getHeaders()
    })

    const data = await response.json()

    if (!response.ok) {
      throw new Error(data.message || 'Failed to publish results')
    }

    successMessage.value = data.message
    await fetchExaminations()
  } catch (error) {
    errorMessage.value = error.message
  }
}

onMounted(() => {
  fetchCourses()
  fetchExaminations()
  fetchExaminers()
})
</script>

<template>
  <PortalLayout role="admin">
    <PageHeader
      title="Examination Management"
      description="Create, manage and monitor examinations."
    >
      <template v-if="!showForm" #actions>
        <button
          type="button"
          class="it-btn it-btn--primary"
          @click="openCreateForm"
        >
          + Create Examination
        </button>
      </template>
    </PageHeader>

    <AlertBanner type="success" :message="successMessage" />
    <AlertBanner type="danger" :message="errorMessage" />

    <DataCard
      v-if="showForm"
      :title="editingId ? 'Edit Examination' : 'Create Examination'"
    >
      <form @submit.prevent="saveExamination">
        <h3 class="it-form-section-title">Basic Information</h3>

        <div class="it-form-grid">
          <div class="it-field it-col-6">
            <label for="examCourse" class="it-label">Select Course</label>
            <select id="examCourse" class="it-select" v-model="form.course_id" required>
              <option value="" disabled>Select course</option>
              <option v-for="course in courses" :key="course.id" :value="course.id">
                {{ course.course_code }} - {{ course.course_name }}
              </option>
            </select>
          </div>

          <div class="it-field it-col-6">
            <label for="examName" class="it-label">Examination Name</label>
            <input
              id="examName"
              type="text"
              class="it-input"
              v-model="form.examination_name"
              placeholder="Enter examination name"
              required
            >
          </div>

          <div class="it-field it-col-4">
            <label for="examType" class="it-label">Examination Type</label>
            <select id="examType" class="it-select" v-model="form.examination_type" required>
              <option value="" disabled>Select Type</option>
              <option value="viva">Viva</option>
              <option value="practical">Practical</option>
              <option value="theory">Theory</option>
            </select>
          </div>

          <div class="it-field it-col-4">
            <label for="examDuration" class="it-label">Duration (Minutes)</label>
            <input
              id="examDuration"
              type="number"
              class="it-input"
              v-model="form.duration"
              min="1"
              required
            >
          </div>

          <div class="it-field it-col-4">
            <label for="examMarks" class="it-label">Maximum Marks</label>
            <input
              id="examMarks"
              type="number"
              class="it-input"
              v-model="form.maximum_marks"
              min="1"
              required
            >
          </div>
        </div>

        <hr class="it-divider">

        <h3 class="it-form-section-title">Slot Creation & Booking Period</h3>

        <div class="it-form-grid">
          <div class="it-field it-col-6">
            <label for="slotCreationStart" class="it-label">Slot Creation Start</label>
            <input
              id="slotCreationStart"
              type="datetime-local"
              class="it-input"
              v-model="form.slot_creation_start"
              required
            >
          </div>

          <div class="it-field it-col-6">
            <label for="slotCreationEnd" class="it-label">Slot Creation End</label>
            <input
              id="slotCreationEnd"
              type="datetime-local"
              class="it-input"
              v-model="form.slot_creation_end"
              required
            >
          </div>

          <div class="it-field it-col-6">
            <label for="slotBookingStart" class="it-label">Slot Booking Start</label>
            <input
              id="slotBookingStart"
              type="datetime-local"
              class="it-input"
              v-model="form.slot_booking_start"
              required
            >
          </div>

          <div class="it-field it-col-6">
            <label for="slotBookingEnd" class="it-label">Slot Booking End</label>
            <input
              id="slotBookingEnd"
              type="datetime-local"
              class="it-input"
              v-model="form.slot_booking_end"
              required
            >
          </div>
        </div>

        <hr class="it-divider">

        <h3 class="it-form-section-title">Examination Instructions</h3>

        <div class="it-field">
          <label for="examInstructions" class="it-label">Student Instructions</label>
          <textarea
            id="examInstructions"
            class="it-textarea"
            v-model="form.instructions"
            rows="4"
            placeholder="Enter instructions for students..."
          ></textarea>
        </div>

        <hr class="it-divider">

        <h3 class="it-form-section-title">Examiner Assignment</h3>

        <div class="it-field">
          <p v-if="editingId" class="it-text-secondary it-mb-2">
            Currently Assigned Examiner:
            <strong class="it-cell-strong">{{ currentExaminerName }}</strong>
          </p>

          <label for="examExaminer" class="it-label">Assign Examiner</label>
          <select
            id="examExaminer"
            class="it-select"
            v-model="form.examiner_id"
            :disabled="editingId !== null && editingStatus.toLowerCase() === 'completed'"
            required
          >
            <option value="" disabled>Select Examiner</option>
            <option v-for="examiner in examiners" :key="examiner.id" :value="examiner.id">
              {{ examiner.name }} (ID: {{ examiner.id }})
            </option>
          </select>

          <small
            v-if="editingId !== null && editingStatus.toLowerCase() === 'completed'"
            class="it-text-danger"
          >
            Completed examinations cannot have their assigned examiner changed.
          </small>
        </div>

        <div class="it-actions it-mt-3">
          <button type="submit" class="it-btn it-btn--primary">
            {{ editingId ? 'Update Examination' : 'Create Examination' }}
          </button>

          <button type="button" class="it-btn it-btn--secondary" @click="closeForm">
            Cancel
          </button>
        </div>
      </form>
    </DataCard>

    <DataCard title="Examination List" flush>
      <template #header-actions>
        <StatusBadge :label="`${examinations.length} Examinations`" variant="neutral" />
      </template>

      <template #toolbar>
        <div class="it-filter-bar">
          <input
            type="text"
            class="it-input it-filter-bar__grow"
            v-model="search"
            placeholder="Search by examination name or ID"
            @keyup.enter="fetchExaminations"
          >
          <button type="button" class="it-btn it-btn--secondary" @click="fetchExaminations">
            Search
          </button>
          <button type="button" class="it-btn it-btn--secondary" @click="clearSearch">
            Clear
          </button>
        </div>
      </template>

      <LoadingState v-if="loading" message="Loading examinations..." />

      <div v-else-if="examinations.length > 0" class="it-table-wrap">
        <table class="it-table">
          <thead>
            <tr>
              <th>ID</th>
              <th>Examination</th>
              <th>Course ID</th>
              <th>Type</th>
              <th>Duration</th>
              <th>Max Marks</th>
              <th>Status</th>
              <th>Slot Creation</th>
              <th>Student Booking</th>
              <th>Results</th>
              <th>Assigned Examiner</th>
              <th>Actions</th>
            </tr>
          </thead>

          <tbody>
            <tr v-for="exam in examinations" :key="exam.id">
              <td class="it-cell-strong">#{{ exam.id }}</td>
              <td class="it-cell-strong">{{ exam.examination_name }}</td>
              <td>{{ exam.course_id }}</td>
              <td>
                <StatusBadge :label="exam.examination_type" variant="teal" />
              </td>
              <td class="it-cell-nowrap">{{ exam.duration }} min</td>
              <td>{{ exam.maximum_marks }}</td>
              <td>
                <StatusBadge
                  :label="exam.status"
                  :variant="exam.status?.toLowerCase() === 'completed' ? 'neutral' : 'success'"
                />
              </td>
              <td>
                <div class="it-stack-2">
                  <StatusBadge
                    :label="exam.slot_creation_open ? 'Open' : 'Closed'"
                    :variant="exam.slot_creation_open ? 'success' : 'neutral'"
                  />
                  <button
                    type="button"
                    class="it-btn it-btn--secondary it-btn--sm"
                    :disabled="exam.status?.toLowerCase() === 'completed'"
                    @click="updateSlotCreation(exam.id, !exam.slot_creation_open)"
                  >
                    {{ exam.slot_creation_open ? 'Close' : 'Open' }}
                  </button>
                </div>
              </td>
              <td>
                <div class="it-stack-2">
                  <StatusBadge
                    :label="exam.booking_open ? 'Open' : 'Closed'"
                    :variant="exam.booking_open ? 'success' : 'neutral'"
                  />
                  <button
                    type="button"
                    class="it-btn it-btn--secondary it-btn--sm"
                    :disabled="exam.status?.toLowerCase() === 'completed'"
                    @click="updateBooking(exam.id, !exam.booking_open)"
                  >
                    {{ exam.booking_open ? 'Close' : 'Open' }}
                  </button>
                </div>
              </td>
              <td>
                <div class="it-stack-2">
                  <StatusBadge
                    :label="exam.results_published ? 'Published' : 'Not Published'"
                    :variant="exam.results_published ? 'success' : 'neutral'"
                  />
                  <button
                    v-if="exam.status?.toLowerCase() === 'completed' && !exam.results_published"
                    type="button"
                    class="it-btn it-btn--secondary it-btn--sm"
                    @click="publishResults(exam.id)"
                  >
                    Publish
                  </button>
                </div>
              </td>
              <td>{{ exam.examiner_name || 'Not assigned' }}</td>
              <td>
                <div class="it-actions it-actions--stack">
                  <button
                    type="button"
                    class="it-btn it-btn--secondary it-btn--sm"
                    @click="editExamination(exam)"
                  >
                    Edit
                  </button>
                  <button
                    type="button"
                    class="it-btn it-btn--danger it-btn--sm"
                    @click="deleteExamination(exam.id)"
                  >
                    Delete
                  </button>
                </div>
              </td>
            </tr>
          </tbody>
        </table>
      </div>

      <EmptyState
        v-else
        title="No Examinations Found"
        description="Create an examination to get started."
      />
    </DataCard>
  </PortalLayout>
</template>
