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

const API_URL = apiUrl('/api/admin/courses')

const courses = ref([])
const loading = ref(false)
const errorMessage = ref('')
const successMessage = ref('')

const form = ref({
  course_code: '',
  course_name: '',
  description: '',
  status: 'active'
})

const showForm = ref(false)
const editingId = ref(null)

function getToken() {
  return localStorage.getItem('access_token')
}

function getHeaders() {
  return {
    'Content-Type': 'application/json',
    Authorization: `Bearer ${getToken()}`
  }
}

async function fetchCourses() {
  loading.value = true
  errorMessage.value = ''

  try {
    const response = await fetch(API_URL, {
      method: 'GET',
      headers: getHeaders()
    })

    const data = await response.json()

    if (!response.ok) {
      throw new Error(data.message || data.msg || 'Failed to load data')
    }

    courses.value = data.courses
  } catch (error) {
    errorMessage.value = error.message
  } finally {
    loading.value = false
  }
}

function openCreateForm() {
  editingId.value = null
  form.value = {
    course_code: '',
    course_name: '',
    description: '',
    status: 'active'
  }
  showForm.value = true
}

function openEditForm(course) {
  editingId.value = course.id
  form.value = {
    course_code: course.course_code,
    course_name: course.course_name,
    description: course.description || '',
    status: course.status
  }
  showForm.value = true
}

async function saveCourse() {
  errorMessage.value = ''
  successMessage.value = ''

  const isEditing = editingId.value !== null
  const url = isEditing ? `${API_URL}/${editingId.value}` : API_URL
  const method = isEditing ? 'PUT' : 'POST'

  try {
    const response = await fetch(url, {
      method,
      headers: getHeaders(),
      body: JSON.stringify(form.value)
    })

    const data = await response.json()

    if (!response.ok) {
      throw new Error(data.message || data.msg || 'Unable to save course')
    }

    successMessage.value = data.message
    showForm.value = false
    await fetchCourses()
  } catch (error) {
    errorMessage.value = error.message
  }
}

async function deleteCourse(course) {
  const confirmed = window.confirm(
    `Are you sure you want to delete ${course.course_name}?`
  )

  if (!confirmed) {
    return
  }

  errorMessage.value = ''
  successMessage.value = ''

  try {
    const response = await fetch(`${API_URL}/${course.id}`, {
      method: 'DELETE',
      headers: getHeaders()
    })

    const data = await response.json()

    if (!response.ok) {
      throw new Error(data.message || data.msg || 'Unable to delete course')
    }

    successMessage.value = data.message
    await fetchCourses()
  } catch (error) {
    errorMessage.value = error.message
  }
}

onMounted(() => {
  fetchCourses()
})
</script>

<template>
  <PortalLayout role="admin">
    <PageHeader
      title="Course Management"
      description="Create, update and manage examination courses."
    >
      <template v-if="!showForm" #actions>
        <button
          type="button"
          class="it-btn it-btn--primary"
          @click="openCreateForm"
        >
          + Add Course
        </button>
      </template>
    </PageHeader>

    <AlertBanner type="success" :message="successMessage" />
    <AlertBanner type="danger" :message="errorMessage" />

    <DataCard
      v-if="showForm"
      :title="editingId !== null ? 'Edit Course' : 'Add New Course'"
    >
      <form @submit.prevent="saveCourse">
        <div class="it-form-grid">
          <div class="it-field it-col-6">
            <label for="courseCode" class="it-label">Course Code</label>
            <input
              id="courseCode"
              type="text"
              class="it-input"
              v-model.trim="form.course_code"
              placeholder="Enter course code"
              required
            >
          </div>

          <div class="it-field it-col-6">
            <label for="courseName" class="it-label">Course Name</label>
            <input
              id="courseName"
              type="text"
              class="it-input"
              v-model.trim="form.course_name"
              placeholder="Enter course name"
              required
            >
          </div>

          <div class="it-field it-col-12">
            <label for="courseDescription" class="it-label">Description</label>
            <textarea
              id="courseDescription"
              class="it-textarea"
              v-model.trim="form.description"
              rows="3"
              placeholder="Enter course description"
            ></textarea>
          </div>

          <div class="it-field it-col-6">
            <label for="courseStatus" class="it-label">Status</label>
            <select
              id="courseStatus"
              class="it-select"
              v-model.trim="form.status"
              required
            >
              <option value="active">Active</option>
              <option value="inactive">Inactive</option>
            </select>
          </div>
        </div>

        <div class="it-actions it-mt-3">
          <button type="submit" class="it-btn it-btn--primary">
            {{ editingId !== null ? 'Update Course' : 'Create Course' }}
          </button>

          <button
            type="button"
            class="it-btn it-btn--secondary"
            @click="showForm = false"
          >
            Cancel
          </button>
        </div>
      </form>
    </DataCard>

    <DataCard title="All Courses" flush>
      <template #header-actions>
        <StatusBadge :label="`${courses.length} Courses`" variant="neutral" />
      </template>

      <LoadingState v-if="loading" message="Loading courses..." />

      <div v-else-if="courses.length > 0" class="it-table-wrap">
        <table class="it-table">
          <thead>
            <tr>
              <th>ID</th>
              <th>Course Code</th>
              <th>Course Name</th>
              <th>Description</th>
              <th>Status</th>
              <th>Actions</th>
            </tr>
          </thead>

          <tbody>
            <tr v-for="course in courses" :key="course.id">
              <td class="it-cell-strong">#{{ course.id }}</td>
              <td class="it-cell-strong">{{ course.course_code }}</td>
              <td>{{ course.course_name }}</td>
              <td>{{ course.description || '—' }}</td>
              <td>
                <StatusBadge
                  :label="course.status"
                  :variant="course.status.toLowerCase() === 'active' ? 'success' : 'neutral'"
                />
              </td>
              <td>
                <div class="it-actions">
                  <button
                    type="button"
                    class="it-btn it-btn--secondary it-btn--sm"
                    @click="openEditForm(course)"
                  >
                    Edit
                  </button>

                  <button
                    type="button"
                    class="it-btn it-btn--danger it-btn--sm"
                    @click="deleteCourse(course)"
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
        title="No Courses Found"
        description="Add your first course to get started."
      />
    </DataCard>
  </PortalLayout>
</template>
