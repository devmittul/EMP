<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import PortalLayout from '@/components/layout/PortalLayout.vue'
import PageHeader from '@/components/common/PageHeader.vue'
import DataCard from '@/components/common/DataCard.vue'
import StatusBadge from '@/components/common/StatusBadge.vue'
import AlertBanner from '@/components/common/AlertBanner.vue'
import LoadingState from '@/components/common/LoadingState.vue'

const route = useRoute()
const router = useRouter()

const API_URL = 'http://127.0.0.1:5000'
const bookingId = route.params.booking_id

const booking = ref(null)
const rubrics = ref([])
const marks = ref({})
const remarks = ref('')

const loading = ref(false)
const submitting = ref(false)
const error = ref('')
const success = ref('')

const totalMarks = computed(() => {
  return Object.values(marks.value).reduce(
    (total, mark) => total + (Number(mark) || 0),
    0
  )
})

const fetchEvaluationDetails = async () => {
  loading.value = true
  error.value = ''

  try {
    const response = await fetch(
      `${API_URL}/api/examiner/bookings/${bookingId}/evaluate`,
      {
        headers: {
          Authorization: `Bearer ${localStorage.getItem('access_token')}`
        }
      }
    )

    const data = await response.json()

    if (!response.ok) {
      throw new Error(data.message || 'Failed to load evaluation details')
    }

    booking.value = data.booking
    rubrics.value = data.rubrics

    rubrics.value.forEach((rubric) => {
      marks.value[rubric.rubric_id] = ''
    })
  } catch (err) {
    error.value = err.message
  } finally {
    loading.value = false
  }
}

const submitEvaluation = async () => {
  error.value = ''
  success.value = ''

  for (const rubric of rubrics.value) {
    const mark = marks.value[rubric.rubric_id]

    if (
      mark === '' ||
      !Number.isFinite(Number(mark)) ||
      Number(mark) < 0 ||
      Number(mark) > rubric.max_marks
    ) {
      error.value = `Enter valid marks for ${rubric.criterion_name}`
      return
    }
  }

  if (totalMarks.value > booking.value.maximum_marks) {
    error.value = 'Total marks exceed examination maximum'
    return
  }

  submitting.value = true

  try {
    const response = await fetch(
      `${API_URL}/api/examiner/bookings/${bookingId}/evaluate`,
      {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          Authorization: `Bearer ${localStorage.getItem('access_token')}`
        },
        body: JSON.stringify({
          marks: rubrics.value.map((rubric) => ({
            rubric_id: rubric.rubric_id,
            marks_obtained: Number(marks.value[rubric.rubric_id])
          })),
          remarks: remarks.value
        })
      }
    )

    const data = await response.json()

    if (!response.ok) {
      throw new Error(data.message || 'Evaluation submission failed')
    }

    success.value = 'Evaluation submitted successfully!'
  } catch (err) {
    error.value = err.message
  } finally {
    submitting.value = false
  }
}

onMounted(fetchEvaluationDetails)
</script>

<template>
  <PortalLayout role="examiner">
    <PageHeader
      title="Student Evaluation"
      description="Evaluate the student's performance and assign marks."
    >
      <template #actions>
        <button
          type="button"
          class="it-btn it-btn--secondary"
          @click="router.back()"
        >
          Back
        </button>
      </template>
    </PageHeader>

    <DataCard v-if="loading">
      <LoadingState message="Loading evaluation details..." />
    </DataCard>

    <AlertBanner type="danger" :message="error" />
    <AlertBanner type="success" :message="success" />

    <div v-if="booking && !loading" class="it-stack-3">
      <DataCard title="Student Details">
        <div class="it-eval-header">
          <div class="it-stack-2">
            <div>
              <span class="it-text-meta">Student Name</span>
              <h3 class="it-section-title">{{ booking.student_name }}</h3>
            </div>
            <div>
              <span class="it-text-meta">Examination</span>
              <div class="it-cell-strong">{{ booking.examination_name }}</div>
            </div>
          </div>

          <div class="it-max-box">
            <span class="it-text-meta">Maximum Marks</span>
            <span class="it-max-box__value">{{ booking.maximum_marks }}</span>
          </div>
        </div>
      </DataCard>

      <form class="it-stack-3" @submit.prevent="submitEvaluation">
        <div class="it-criteria-head">
          <h2 class="it-section-title">Evaluation Criteria</h2>
          <StatusBadge :label="`${rubrics.length} Criteria`" variant="neutral" />
        </div>

        <DataCard
          v-for="(rubric, index) in rubrics"
          :key="rubric.rubric_id"
          :title="`Criterion ${index + 1}: ${rubric.criterion_name}`"
        >
          <template #header-actions>
            <StatusBadge :label="`Max: ${rubric.max_marks} marks`" variant="teal" />
          </template>

          <p v-if="rubric.description" class="it-text-secondary it-mb-2">
            {{ rubric.description }}
          </p>

          <div class="it-field">
            <label :for="`rubric-${rubric.rubric_id}`" class="it-label">
              Marks Awarded
            </label>
            <input
              :id="`rubric-${rubric.rubric_id}`"
              type="number"
              class="it-input"
              v-model="marks[rubric.rubric_id]"
              min="0"
              :max="rubric.max_marks"
              step="any"
              required
              placeholder="Enter marks"
            >
            <span class="it-text-meta">
              Enter a value between 0 and {{ rubric.max_marks }}.
            </span>
          </div>
        </DataCard>

        <DataCard title="Total Marks">
          <div class="it-eval-total">
            <p class="it-text-secondary it-mb-0">
              Combined marks for all criteria
            </p>
            <div class="it-eval-total__score">
              {{ totalMarks }}
              <span class="it-eval-total__max">/ {{ booking.maximum_marks }}</span>
            </div>
          </div>
        </DataCard>

        <DataCard title="Overall Remarks">
          <div class="it-field">
            <label for="examinerRemarks" class="it-label">Examiner Comments</label>
            <textarea
              id="examinerRemarks"
              class="it-textarea"
              v-model="remarks"
              rows="4"
              placeholder="Enter examiner remarks"
            ></textarea>
          </div>
        </DataCard>

        <div class="it-actions it-eval-actions">
          <button
            type="button"
            class="it-btn it-btn--secondary"
            @click="router.back()"
          >
            Cancel
          </button>

          <button
            type="submit"
            class="it-btn it-btn--primary"
            :disabled="submitting"
          >
            {{ submitting ? 'Submitting...' : 'Submit Evaluation' }}
          </button>
        </div>
      </form>
    </div>
  </PortalLayout>
</template>

<style scoped>
.it-eval-header {
  display: flex;
  flex-wrap: wrap;
  align-items: flex-start;
  justify-content: space-between;
  gap: var(--it-space-2);
}

.it-max-box {
  background-color: var(--it-bg);
  border: 1px solid var(--it-border);
  border-radius: var(--it-radius);
  padding: var(--it-space-2) var(--it-space-3);
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 4px;
}

.it-max-box__value {
  font-size: 24px;
  font-weight: 700;
  line-height: 1.2;
  color: var(--it-primary);
  font-variant-numeric: tabular-nums;
}

.it-criteria-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: var(--it-space-2);
}

.it-eval-total {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: var(--it-space-2);
}

.it-eval-total__score {
  font-size: 24px;
  font-weight: 700;
  color: var(--it-primary);
  font-variant-numeric: tabular-nums;
}

.it-eval-total__max {
  font-size: 16px;
  font-weight: 500;
  color: var(--it-text-secondary);
}

.it-eval-actions {
  justify-content: flex-end;
}
</style>
