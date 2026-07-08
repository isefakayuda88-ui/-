<script setup lang="ts">
import { ref } from 'vue';

import { AdminClient, type AdminMetric } from '../api/adminClient';

const metrics = ref<AdminMetric[]>([]);
void new AdminClient().metrics().then((items) => {
  metrics.value = items;
});
</script>

<template>
  <section class="page">
    <div class="metric-grid">
      <div v-for="metric in metrics" :key="metric.label" class="metric">
        <strong>{{ metric.value }}</strong>
        <div>{{ metric.label }}</div>
        <small>{{ metric.trend }}</small>
      </div>
    </div>
  </section>
</template>
