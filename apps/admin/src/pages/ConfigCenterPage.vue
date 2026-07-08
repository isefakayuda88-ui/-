<script setup lang="ts">
import { Upload } from '@lucide/vue';

import SchemaForm from '../components/SchemaForm.vue';
</script>

<template>
  <section class="page">
    <div class="panel">
      <div class="panel-header">
        <strong>配置中心</strong>
        <el-button type="primary" :icon="Upload">发布配置</el-button>
      </div>
      <div class="panel-body">
        <SchemaForm />
      </div>
    </div>
  </section>
</template>
