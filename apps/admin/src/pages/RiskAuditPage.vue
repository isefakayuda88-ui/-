<script setup lang="ts">
import { Shield } from '@lucide/vue';

import RiskAuditTable from '../components/RiskAuditTable.vue';
</script>

<template>
  <section class="page">
    <div class="panel">
      <div class="panel-header">
        <strong>风控与审计</strong>
        <el-button :icon="Shield">解除限流</el-button>
      </div>
      <div class="panel-body">
        <RiskAuditTable />
      </div>
    </div>
  </section>
</template>
