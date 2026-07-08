<script setup lang="ts">
import { RotateCcw, Upload } from '@lucide/vue';
</script>

<template>
  <el-space>
    <el-button type="primary" :icon="Upload">发布</el-button>
    <el-button :icon="RotateCcw">回滚</el-button>
  </el-space>
</template>
