<template>
  <StatCard :title="title" :value="value" />
</template>

<script setup>
import StatCard from '@/components/common/StatCard.vue'

defineProps({
  title: String,
  value: [Number, String]
})
</script>
