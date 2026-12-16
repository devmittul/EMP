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

const RUBRIC_API_URL = apiUrl('/api/admin/rubrics')
const EXAM_API_URL = apiUrl('/api/admin/examinations')

const rubrics = ref([])
const examinations = ref([])

const examinationId = ref('')
const criterionName = ref('')
const maxMarks = ref('')
const weightage = ref('')
const description = ref('')

const editingId = ref(null)

const errorMessage = ref('')
const successMessage = ref('')
const loading = ref(false)

function getHeaders() {
  const token = localStorage.getItem('access_token')
  return {
    'Content-Type': 'application/json',
    Authorization: `Bearer ${token}`
  }
}

async function fetchExaminations() {
  try {
    const response = await fetch(EXAM_API_URL, {
      method: 'GET',
      headers: getHeaders()
    })

    const data = await response.json()

    if (!response.ok) {
      throw new Error(data.message || 'Failed to fetch examinations')
    }

    examinations.value = data.examinations
  } catch (error) {
    errorMessage.value = error.message
  }
}

async function fetchRubrics() {
  errorMessage.value = ''
  loading.value = true

  try {
    const response = await fetch(RUBRIC_API_URL, {
      method: 'GET',
      headers: getHeaders()
    })

    const data = await response.json()

    if (!response.ok) {
      throw new Error(data.message || 'Failed to fetch rubrics')
    }

    rubrics.value = data.rubrics
  } catch (error) {
    errorMessage.value = error.message
  } finally {
    loading.value = false
  }
}

function resetForm() {
  examinationId.value = ''
  criterionName.value = ''
  maxMarks.value = ''
  weightage.value = ''
  description.value = ''
  editingId.value = null
}

async function saveRubric() {
  errorMessage.value = ''
  successMessage.value = ''

  const rubricData = {
    examination_id: examinationId.value,
    criterion_name: criterionName.value,
    max_marks: maxMarks.value,
    weightage: weightage.value,
    description: description.value
  }

  const isEditing = editingId.value !== null
  const url = isEditing ? `${RUBRIC_API_URL}/${editingId.value}` : RUBRIC_API_URL
  const method = isEditing ? 'PUT' : 'POST'

  try {
    const response = await fetch(url, {
      method,
      headers: getHeaders(),
      body: JSON.stringify(rubricData)
    })

    const data = await response.json()

    if (!response.ok) {
      throw new Error(data.message || 'Failed to save rubric')
    }

    successMessage.value = data.message
    resetForm()
    await fetchRubrics()
  } catch (error) {
    errorMessage.value = error.message
  }
}

function editRubric(rubric) {
  editingId.value = rubric.id
  examinationId.value = rubric.examination_id
  criterionName.value = rubric.criterion_name
  maxMarks.value = rubric.max_marks
  weightage.value = rubric.weightage
  description.value = rubric.description || ''
}

async function deleteRubric(rubricId) {
  const confirmed = window.confirm('Are you sure you want to delete this rubric?')
  if (!confirmed) {
    return
  }

  errorMessage.value = ''
  successMessage.value = ''

  try {
    const response = await fetch(`${RUBRIC_API_URL}/${rubricId}`, {
      method: 'DELETE',
      headers: getHeaders()
    })

    const data = await response.json()

    if (!response.ok) {
      throw new Error(data.message || 'Failed to delete rubric')
    }

    successMessage.value = data.message
    await fetchRubrics()
  } catch (error) {
    errorMessage.value = error.message
  }
}

onMounted(() => {
  fetchExaminations()
  fetchRubrics()
})
</script>

<template>
  <PortalLayout role="admin">
    <PageHeader
      title="Rubric Management"
      description="Create and manage examination evaluation criteria."
    />

    <AlertBanner type="success" :message="successMessage" />
    <AlertBanner type="danger" :message="errorMessage" />

    <DataCard :title="editingId !== null ? 'Edit Rubric' : 'Create New Rubric'">
      <form @submit.prevent="saveRubric">
        <div class="it-form-grid">
          <div class="it-field it-col-6">
            <label for="rubricExam" class="it-label">Examination</label>
            <select
              id="rubricExam"
              class="it-select"
              v-model="examinationId"
              required
            >
              <option value="" disabled>Select Examination</option>
              <option
                v-for="exam in examinations"
                :key="exam.id"
                :value="exam.id"
              >
                {{ exam.examination_name }}
              </option>
            </select>
          </div>

          <div class="it-field it-col-6">
            <label for="criterionName" class="it-label">Criterion Name</label>
            <input
              id="criterionName"
              type="text"
              class="it-input"
              v-model="criterionName"
              placeholder="Enter criterion name"
              required
            >
          </div>

          <div class="it-field it-col-6">
            <label for="rubricMaxMarks" class="it-label">Maximum Marks</label>
            <input
              id="rubricMaxMarks"
              type="number"
              class="it-input"
              v-model="maxMarks"
              min="1"
              placeholder="Enter maximum marks"
              required
            >
          </div>

          <div class="it-field it-col-6">
            <label for="rubricWeightage" class="it-label">Weightage</label>
            <input
              id="rubricWeightage"
              type="number"
              class="it-input"
              v-model="weightage"
              min="0.01"
              step="any"
              placeholder="Enter weightage"
              required
            >
          </div>

          <div class="it-field it-col-12">
            <label for="rubricDescription" class="it-label">Description</label>
            <textarea
              id="rubricDescription"
              class="it-textarea"
              v-model="description"
              rows="3"
              placeholder="Enter criterion description..."
            ></textarea>
          </div>
        </div>

        <div class="it-actions it-mt-3">
          <button type="submit" class="it-btn it-btn--primary">
            {{ editingId !== null ? 'Update Rubric' : 'Create Rubric' }}
          </button>

          <button
            v-if="editingId !== null"
            type="button"
            class="it-btn it-btn--secondary"
            @click="resetForm"
          >
            Cancel
          </button>
        </div>
      </form>
    </DataCard>

    <DataCard title="All Rubrics" flush>
      <template #header-actions>
        <StatusBadge :label="`${rubrics.length} Rubrics`" variant="neutral" />
      </template>

      <LoadingState v-if="loading" message="Loading rubrics..." />

      <div v-else-if="rubrics.length > 0" class="it-table-wrap">
        <table class="it-table">
          <thead>
            <tr>
              <th>ID</th>
              <th>Examination</th>
              <th>Criterion Name</th>
              <th>Maximum Marks</th>
              <th>Weightage</th>
              <th>Description</th>
              <th>Actions</th>
            </tr>
          </thead>

          <tbody>
            <tr v-for="rubric in rubrics" :key="rubric.id">
              <td class="it-cell-strong">#{{ rubric.id }}</td>
              <td>{{ rubric.examination_name }}</td>
              <td class="it-cell-strong">{{ rubric.criterion_name }}</td>
              <td>{{ rubric.max_marks }}</td>
              <td>
                <StatusBadge :label="`Weight: ${rubric.weightage}`" variant="teal" />
              </td>
              <td>{{ rubric.description || '—' }}</td>
              <td>
                <div class="it-actions">
                  <button
                    type="button"
                    class="it-btn it-btn--secondary it-btn--sm"
                    @click="editRubric(rubric)"
                  >
                    Edit
                  </button>

                  <button
                    type="button"
                    class="it-btn it-btn--danger it-btn--sm"
                    @click="deleteRubric(rubric.id)"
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
        title="No Rubrics Found"
        description="Create a rubric to get started."
      />
    </DataCard>
  </PortalLayout>
</template>
