<script setup>
import { ref, onMounted } from 'vue'
import { accessToken } from '@/stores/auth'
import PortalLayout from '@/components/layout/PortalLayout.vue'
import PageHeader from '@/components/common/PageHeader.vue'
import StatCard from '@/components/common/StatCard.vue'
import AlertBanner from '@/components/common/AlertBanner.vue'
import LoadingState from '@/components/common/LoadingState.vue'
import DataCard from '@/components/common/DataCard.vue'
import { apiUrl } from '@/config/api'

const statistics = ref({})
const loading = ref(true)
const errorMessage = ref('')

async function fetchStatistics() {
  loading.value = true
  errorMessage.value = ''

  try {
    const response = await fetch(apiUrl('/api/admin/dashboard'), {
      method: 'GET',
      headers: {
        Authorization: `Bearer ${accessToken.value}`
      }
    })
    const data = await response.json()

    if (!response.ok) {
      throw new Error(data.message || 'Failed to fetch dashboard statistics')
    }

    statistics.value = data.statistics
  } catch (error) {
    errorMessage.value = error.message
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  fetchStatistics()
})
</script>

<template>
  <PortalLayout role="admin">
    <PageHeader
      title="Admin Dashboard"
      description="Manage your examination portal from one place."
    >
      <template #actions>
        <button
          type="button"
          class="it-btn it-btn--primary"
          :disabled="loading"
          @click="fetchStatistics"
        >
          {{ loading ? 'Refreshing...' : 'Refresh' }}
        </button>
      </template>
    </PageHeader>

    <DataCard v-if="loading">
      <LoadingState message="Loading examination portal statistics..." />
    </DataCard>

    <AlertBanner v-else-if="errorMessage" type="danger" :message="errorMessage" />

    <section v-else class="it-stack-2">
      <h2 class="it-section-title">Portal Statistics</h2>

      <div class="it-stats-grid">
        <StatCard title="Total Courses" :value="statistics.total_courses" />
        <StatCard title="Total Examinations" :value="statistics.total_examinations" />
        <StatCard title="Total Examiners" :value="statistics.total_examiners" />
        <StatCard title="Total Students" :value="statistics.total_students" />
        <StatCard title="Total Examination Slots" :value="statistics.total_slots" />
        <StatCard title="Total Bookings" :value="statistics.total_bookings" />
      </div>
    </section>
  </PortalLayout>
</template>

<style scoped>
.it-stats-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: var(--it-space-2);
}

@media (max-width: 1024px) {
  .it-stats-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}

@media (max-width: 640px) {
  .it-stats-grid {
    grid-template-columns: 1fr;
  }
}
</style>
