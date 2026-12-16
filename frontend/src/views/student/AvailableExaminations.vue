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

const examinations = ref([])
const courses = ref([])

const search = ref('')
const selectedCourse = ref('')

const loading = ref(false)
const errorMessage = ref('')

const selectedExamId = ref(null)
const slots = ref([])
const slotsLoading = ref(false)
const slotsError = ref('')

const bookingLoadingSlotId = ref(null)
const bookingMessage = ref('')
const bookingError = ref('')

const bookedSlotIds = ref([])

function getHeaders() {
  return {
    Authorization: `Bearer ${localStorage.getItem('access_token')}`
  }
}

async function fetchExaminations() {
  loading.value = true
  errorMessage.value = ''

  try {
    const params = new URLSearchParams()

    if (search.value.trim()) {
      params.append('search', search.value.trim())
    }

    if (selectedCourse.value) {
      params.append('course_id', selectedCourse.value)
    }

    const response = await fetch(
      `${API_URL}/examinations?${params.toString()}`,
      {
        method: 'GET',
        headers: getHeaders()
      }
    )

    const data = await response.json()

    if (!response.ok) {
      throw new Error(data.message || 'Failed to load examinations')
    }

    examinations.value = data.examinations
    courses.value = data.courses
  } catch (error) {
    errorMessage.value = error.message
  } finally {
    loading.value = false
  }
}

function clearFilters() {
  search.value = ''
  selectedCourse.value = ''
  fetchExaminations()
}

async function viewSlots(examId) {
  bookingMessage.value = ''
  bookingError.value = ''

  if (selectedExamId.value === examId) {
    selectedExamId.value = null
    slots.value = []
    slotsError.value = ''
    return
  }

  selectedExamId.value = examId
  slots.value = []
  slotsError.value = ''
  slotsLoading.value = true

  try {
    const response = await fetch(
      `${API_URL}/examinations/${examId}/slots`,
      {
        method: 'GET',
        headers: getHeaders()
      }
    )

    const data = await response.json()

    if (!response.ok) {
      throw new Error(data.message || 'Failed to load slots')
    }

    slots.value = data.slots
  } catch (error) {
    slotsError.value = error.message
  } finally {
    slotsLoading.value = false
  }
}

async function bookSlot(slotId) {
  bookingLoadingSlotId.value = slotId
  bookingMessage.value = ''
  bookingError.value = ''

  try {
    const response = await fetch(
      `${API_URL}/slots/${slotId}/book`,
      {
        method: 'POST',
        headers: getHeaders()
      }
    )

    const data = await response.json()

    if (!response.ok) {
      throw new Error(data.message || 'Booking failed')
    }

    bookingMessage.value = data.message
    bookedSlotIds.value.push(slotId)

    const slotsResponse = await fetch(
      `${API_URL}/examinations/${selectedExamId.value}/slots`,
      {
        method: 'GET',
        headers: getHeaders()
      }
    )

    const slotsData = await slotsResponse.json()

    if (slotsResponse.ok) {
      slots.value = slotsData.slots
    }
  } catch (error) {
    bookingError.value = error.message
  } finally {
    bookingLoadingSlotId.value = null
  }
}

async function fetchMyBookings() {
  try {
    const response = await fetch(`${API_URL}/bookings`, {
      method: 'GET',
      headers: getHeaders()
    })

    const data = await response.json()

    if (!response.ok) {
      throw new Error(data.message || 'Failed to load your bookings')
    }

    bookedSlotIds.value = data.bookings
      .filter((booking) => booking.booking_status.toLowerCase() !== 'cancelled')
      .map((booking) => booking.slot_id)
  } catch (error) {
    bookingError.value = error.message
  }
}

function getSlotVariant(status) {
  const value = (status || '').toLowerCase()
  if (value === 'available') return 'success'
  if (value === 'full') return 'danger'
  return 'neutral'
}

onMounted(() => {
  fetchExaminations()
  fetchMyBookings()
})
</script>

<template>
  <PortalLayout role="student">
    <PageHeader
      title="Available Examinations"
      description="Browse examinations, explore available slots, and book your examination."
    />

    <AlertBanner type="danger" :message="errorMessage" />

    <DataCard title="Find an Examination">
      <div class="it-filter-grid">
        <div class="it-field it-filter-search">
          <label for="examSearch" class="it-label">Search</label>
          <input
            id="examSearch"
            v-model="search"
            type="text"
            class="it-input"
            placeholder="Search examination or course..."
            @input="fetchExaminations"
          >
        </div>

        <div class="it-field it-filter-course">
          <label for="courseFilter" class="it-label">Course</label>
          <select
            id="courseFilter"
            v-model="selectedCourse"
            class="it-select"
            @change="fetchExaminations"
          >
            <option value="">All Courses</option>
            <option
              v-for="course in courses"
              :key="course.id"
              :value="course.id"
            >
              {{ course.course_code }} - {{ course.course_name }}
            </option>
          </select>
        </div>

        <div class="it-filter-action">
          <button
            type="button"
            class="it-btn it-btn--secondary it-btn--block"
            @click="clearFilters"
          >
            Clear Filters
          </button>
        </div>
      </div>
    </DataCard>

    <DataCard v-if="loading">
      <LoadingState message="Loading examinations..." />
    </DataCard>

    <DataCard v-else-if="examinations.length === 0">
      <EmptyState
        title="No Examinations Found"
        description="Try changing your search or course filters."
      />
    </DataCard>

    <div v-else class="it-exam-grid">
      <section
        v-for="exam in examinations"
        :key="exam.id"
        class="it-exam-card"
        :class="{ 'it-exam-card--expanded': selectedExamId === exam.id }"
      >
        <div class="it-exam-card__top">
          <div class="it-exam-card__badges">
            <StatusBadge :label="exam.course_code" variant="teal" />
            <StatusBadge
              :label="exam.booking_open ? 'Booking Open' : 'Booking Closed'"
              :variant="exam.booking_open ? 'success' : 'neutral'"
            />
          </div>

          <h2 class="it-section-title">{{ exam.examination_name }}</h2>
          <p class="it-text-secondary it-mb-0">{{ exam.course_name }}</p>
        </div>

        <div class="it-exam-card__meta">
          <div class="it-meta-row">
            <span class="it-text-secondary">Type</span>
            <span class="it-cell-strong">{{ exam.examination_type }}</span>
          </div>
          <div class="it-meta-row">
            <span class="it-text-secondary">Duration</span>
            <span class="it-cell-strong">{{ exam.duration }} minutes</span>
          </div>
          <div class="it-meta-row">
            <span class="it-text-secondary">Maximum Marks</span>
            <span class="it-cell-strong">{{ exam.maximum_marks }}</span>
          </div>
          <div class="it-meta-row">
            <span class="it-text-secondary">Examiner</span>
            <span class="it-cell-strong">{{ exam.examiner_name || 'Not assigned' }}</span>
          </div>
        </div>

        <div class="it-exam-card__footer">
          <button
            type="button"
            class="it-btn it-btn--secondary it-btn--block"
            @click="viewSlots(exam.id)"
          >
            {{ selectedExamId === exam.id ? 'Hide Slots' : 'View Available Slots' }}
          </button>
        </div>

        <div v-if="selectedExamId === exam.id" class="it-slots-panel">
          <h3 class="it-form-section-title">Examination Slots</h3>

          <LoadingState v-if="slotsLoading" message="Loading slots..." />

          <AlertBanner v-else-if="slotsError" type="danger" :message="slotsError" />

          <AlertBanner
            v-if="bookingMessage"
            type="success"
            :message="bookingMessage"
            class="it-mb-2"
          />

          <AlertBanner
            v-if="bookingError"
            type="danger"
            :message="bookingError"
            class="it-mb-2"
          />

          <EmptyState
            v-if="!slotsLoading && !slotsError && slots.length === 0"
            title="No Upcoming Slots"
            description="No upcoming slots available."
          />

          <div v-else-if="!slotsLoading && !slotsError" class="it-table-wrap">
            <table class="it-table">
              <thead>
                <tr>
                  <th>Date</th>
                  <th>Time</th>
                  <th>Examiner</th>
                  <th>Seats</th>
                  <th>Status</th>
                  <th>Action</th>
                </tr>
              </thead>

              <tbody>
                <tr v-for="slot in slots" :key="slot.id">
                  <td class="it-cell-nowrap">{{ slot.date }}</td>
                  <td class="it-cell-nowrap">{{ slot.start_time }} - {{ slot.end_time }}</td>
                  <td>{{ slot.examiner_name || 'Not assigned' }}</td>
                  <td class="it-cell-nowrap">
                    {{ slot.available_seats }} / {{ slot.max_student_capacity }}
                  </td>
                  <td>
                    <StatusBadge
                      :label="slot.status"
                      :variant="getSlotVariant(slot.status)"
                    />
                  </td>
                  <td>
                    <button
                      type="button"
                      class="it-btn it-btn--sm"
                      :class="bookedSlotIds.includes(slot.id) ? 'it-btn--secondary' : 'it-btn--primary'"
                      :disabled="
                        bookedSlotIds.includes(slot.id) ||
                        slot.available_seats <= 0 ||
                        slot.status.toLowerCase() !== 'available' ||
                        !exam.booking_open ||
                        (exam.status && !['booking open', 'scheduled'].includes(exam.status.toLowerCase())) ||
                        bookingLoadingSlotId === slot.id
                      "
                      @click="bookSlot(slot.id)"
                    >
                      {{
                        bookedSlotIds.includes(slot.id)
                          ? 'Booked'
                          : bookingLoadingSlotId === slot.id
                            ? 'Booking...'
                            : 'Book'
                      }}
                    </button>
                  </td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>
      </section>
    </div>
  </PortalLayout>
</template>

<style scoped>
.it-filter-grid {
  display: grid;
  grid-template-columns: minmax(0, 2fr) minmax(0, 1.5fr) auto;
  gap: var(--it-space-2);
  align-items: end;
}

.it-exam-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: var(--it-space-2);
  align-items: start;
}

.it-exam-card {
  background-color: var(--it-surface);
  border: 1px solid var(--it-border);
  border-radius: var(--it-radius);
  padding: var(--it-space-3);
  display: flex;
  flex-direction: column;
  gap: var(--it-space-2);
}

.it-exam-card--expanded {
  grid-column: 1 / -1;
}

.it-exam-card__top {
  display: flex;
  flex-direction: column;
  gap: var(--it-space-1);
}

.it-exam-card__badges {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: var(--it-space-1);
  margin-bottom: 4px;
}

.it-exam-card__meta {
  border-top: 1px solid var(--it-border);
  padding-top: var(--it-space-2);
  display: flex;
  flex-direction: column;
  gap: var(--it-space-1);
}

.it-meta-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: var(--it-space-2);
}

.it-slots-panel {
  border-top: 1px solid var(--it-border);
  padding-top: var(--it-space-2);
}

@media (max-width: 1199px) {
  .it-exam-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}

@media (max-width: 767px) {
  .it-filter-grid,
  .it-exam-grid {
    grid-template-columns: 1fr;
  }
}
</style>
