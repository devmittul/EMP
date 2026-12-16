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

const results = ref([])
const loading = ref(true)
const errorMessage = ref('')

const fetchResults = async () => {
  loading.value = true
  errorMessage.value = ''

  try {
    const token = localStorage.getItem('access_token')

    if (!token) {
      errorMessage.value = 'Please log in to view your results.'
      return
    }

    const response = await fetch(apiUrl('/api/student/results'), {
      method: 'GET',
      headers: {
        Authorization: `Bearer ${token}`,
        'Content-Type': 'application/json'
      }
    })

    const data = await response.json()

    if (!response.ok) {
      throw new Error(data.message || 'Failed to load results.')
    }

    results.value = (data.results || []).map((result) => ({
      ...result,
      rubric_marks: result.rubric_marks || []
    }))
  } catch (error) {
    errorMessage.value = error.message || 'Something went wrong.'
  } finally {
    loading.value = false
  }
}

const formatDate = (dateString) => {
  if (!dateString) return 'N/A'

  return new Date(dateString).toLocaleDateString('en-IN', {
    day: '2-digit',
    month: 'short',
    year: 'numeric'
  })
}

onMounted(() => {
  fetchResults()
})
</script>

<template>
  <PortalLayout role="student">
    <PageHeader
      title="Results & Feedback"
      description="View your examination marks and examiner feedback."
    >
      <template #actions>
        <button
          type="button"
          class="it-btn it-btn--primary"
          :disabled="loading"
          @click="fetchResults"
        >
          {{ loading ? 'Refreshing...' : 'Refresh Results' }}
        </button>
      </template>
    </PageHeader>

    <DataCard v-if="loading">
      <LoadingState message="Loading results..." />
    </DataCard>

    <AlertBanner v-else-if="errorMessage" type="danger" :message="errorMessage" />

    <DataCard v-else-if="results.length === 0">
      <EmptyState
        title="No Results Available"
        description="No published examination results are available yet."
      />
    </DataCard>

    <div v-else class="it-stack-3">
      <DataCard
        v-for="result in results"
        :key="result.evaluation_id"
        :title="result.examination_name"
      >
        <template #header-actions>
          <StatusBadge :label="result.status" variant="success" />
        </template>

        <p class="it-text-secondary it-mb-2">{{ result.course_name }}</p>

        <div class="it-result-summary">
          <div class="it-result-metric">
            <span class="it-text-meta">Marks Obtained</span>
            <span class="it-result-score">
              {{ result.total_marks }}
              <span class="it-result-score__max">/ {{ result.maximum_marks }}</span>
            </span>
          </div>

          <div class="it-result-metric">
            <span class="it-text-meta">Examiner</span>
            <span class="it-cell-strong">{{ result.examiner_name || 'N/A' }}</span>
          </div>

          <div class="it-result-metric">
            <span class="it-text-meta">Evaluation Date</span>
            <span class="it-cell-strong">{{ formatDate(result.evaluation_date) }}</span>
          </div>
        </div>

        <div v-if="result.rubric_marks.length > 0" class="it-mt-3">
          <h3 class="it-form-section-title">Rubric-wise Marks</h3>

          <div class="it-table-wrap it-rubric-table-box">
            <table class="it-table">
              <thead>
                <tr>
                  <th>Criterion</th>
                  <th>Weightage</th>
                  <th>Marks Obtained</th>
                  <th>Maximum Marks</th>
                </tr>
              </thead>
              <tbody>
                <tr
                  v-for="rubric in result.rubric_marks"
                  :key="rubric.rubric_id"
                >
                  <td class="it-cell-strong">{{ rubric.criterion_name }}</td>
                  <td>{{ rubric.weightage }}%</td>
                  <td class="it-cell-strong it-score-cell">{{ rubric.marks_obtained }}</td>
                  <td>{{ rubric.max_marks }}</td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>

        <div class="it-feedback-box it-mt-3">
          <h3 class="it-form-section-title">Examiner Feedback</h3>
          <p class="it-text-secondary it-mb-0">
            {{ result.remarks || 'No feedback provided.' }}
          </p>
        </div>
      </DataCard>
    </div>
  </PortalLayout>
</template>

<style scoped>
.it-result-summary {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: var(--it-space-2);
  padding: var(--it-space-2) 0;
  border-top: 1px solid var(--it-border);
  border-bottom: 1px solid var(--it-border);
}

.it-result-metric {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.it-result-score {
  font-size: 24px;
  font-weight: 700;
  line-height: 1.2;
  color: var(--it-primary);
  font-variant-numeric: tabular-nums;
}

.it-result-score__max {
  font-size: 16px;
  font-weight: 500;
  color: var(--it-text-secondary);
}

.it-rubric-table-box {
  border: 1px solid var(--it-border);
  border-radius: var(--it-radius);
  overflow: hidden;
}

.it-score-cell {
  color: var(--it-primary);
}

.it-feedback-box {
  background-color: var(--it-bg);
  border: 1px solid var(--it-border);
  border-radius: var(--it-radius);
  padding: var(--it-space-2);
}

@media (max-width: 767px) {
  .it-result-summary {
    grid-template-columns: 1fr;
  }
}
</style>
